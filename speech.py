"""Dedicated Metal inference worker. Reads one validated script from standard input."""
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import time

import numpy as np
from scipy.signal import resample_poly
import soundfile as sf

from studio import ROOT, RATE, STYLES, Take, reference, phrases
from download_models import S3_REPO

# All weights live in the app folder, even on a Mac with a separate global HF cache.
os.environ.update(HF_HUB_CACHE=str(ROOT / 'models/hub'), HF_HUB_OFFLINE='1',
                  HF_HUB_DISABLE_TELEMETRY='1', TOKENIZERS_PARALLELISM='false')


def progress(percent, detail):
    print('BOLO ' + json.dumps(dict(percent=percent, detail=detail)), flush=True)


def waveform(path, sample_rate):
    samples, rate = sf.read(path, dtype='float32', always_2d=True)
    mono = samples.mean(axis=1)
    if sample_rate != rate:
        mono = resample_poly(mono, sample_rate, rate)
    return mono.astype('float32')


def trim(samples):
    """Keep enough room for quiet consonants and apply short anti-click fades."""
    samples = np.asarray(samples, dtype=np.float32).reshape(-1)
    if not np.all(np.isfinite(samples)) or len(samples) < RATE // 6:
        raise ValueError('Invalid waveform')
    frames = len(samples) // 240
    energy = np.sqrt(np.mean(samples[:frames*240].reshape(-1, 240)**2, axis=1))
    hits = np.flatnonzero(energy > max(0.001, energy.max() * .018))
    if not len(hits):
        raise ValueError('Silent waveform')
    y = samples[max(0, hits[0]-4)*240:(hits[-1]+7)*240].copy()
    n = min(len(y)//2, 144)
    ramp = np.linspace(0., 1., n)
    y[:n] *= ramp
    y[-n:] *= ramp[::-1]
    return y


def tempo(y, speed, *, arjun=False):
    """Time-stretch without shifting pitch. Match the pace and tone of the four clips."""
    if abs(speed-1) < .001 and not arjun:
        return y
    # A/B listening against the office reference showed slightly slower, brighter
    # delivery from the model. Compensate before applying the user's speed.
    filters = [f'atempo={speed * (1.08 if arjun else 1):.6f}']
    if arjun:
        filters.append('highshelf=f=1000:g=-1.8')
    executable = shutil.which('ffmpeg') or '/opt/homebrew/bin/ffmpeg'
    raw = ['-f', 'f32le', '-ar', str(RATE), '-ac', '1']
    process = subprocess.run([executable, '-loglevel', 'error', *raw, '-i', 'pipe:0',
                              '-af', ','.join(filters), *raw, 'pipe:1'],
                              input=y.astype('<f4').tobytes(), stdout=subprocess.PIPE,
                              check=True, timeout=90)
    return np.frombuffer(process.stdout, dtype='<f4').copy()


def stitch(clips, speed, *, arjun=False):
    pieces = []
    for i, (y, gap) in enumerate(clips):
        # Mild gain correction per phrase with a shared ceiling, preserving prosody.
        y = y * np.clip(.085 / max(.0001, y.std()), .60, 2.5)
        if i:
            pieces.append(np.zeros(round(max(.01, clips[i-1][1]-.085)*RATE), np.float32))
        pieces.append(y)
    out = tempo(np.concatenate(pieces), speed, arjun=arjun)
    gain = min(.082 / max(.0001, out.std()), .95 / max(.001, np.abs(out).max()))
    return np.pad(out * gain, (0, int(.12*RATE))).astype(np.float32)


def write_audio(directory, samples):
    directory.mkdir(parents=True, exist_ok=True)
    sf.write(directory/'audio.wav', samples, RATE, subtype='PCM_16')
    sf.write(directory/'audio.mp3', samples, RATE, compression_level=.12)


class Synthesizer:
    def __init__(self):
        import mlx.core as mx
        from mlx_audio.tts.models.chatterbox import Model
        self.mx = mx
        mx.set_cache_limit(512 * 1024**2)
        self.model = Model.from_pretrained(ROOT/'models/voice', s3_tokenizer_repo=S3_REPO)
        self.speaker = None
        self.profiles = {}

    def conditioning(self, take):
        mx = self.mx
        key = (take.voice, take.style if take.voice == 'arjun' else None)
        if key in self.profiles:
            return self.profiles[key]
        prompt = waveform(reference(take.voice, take.style), RATE)
        if take.voice == 'arjun':
            # Use all four complete recordings for identity. Prosody comes from one
            # uninterrupted phrase, so the model never hears an artificial splice.
            if self.speaker is None:
                waves = [mx.array(waveform(reference('arjun', style), 16000)) for style in STYLES]
                embeddings = self.model.ve.embeds_from_wavs(waves, sample_rate=16000)
                self.speaker = self.model.ve.utt_to_spk_embed(embeddings)[None, :]
                mx.eval(self.speaker)
            prompt = prompt[:round(RATE*STYLES[take.style].prompt_end)]
        conds = self.model.prepare_conditionals(mx.array(prompt), RATE)
        if take.voice == 'arjun':
            conds.t3.speaker_emb = self.speaker
        self.profiles[key] = conds
        return conds

    def generate(self, take, seed):
        chunks = phrases(take)
        progress(10, 'Preparing ' + take.voice.title() + '’s voice')
        conds = self.conditioning(take)
        delivery = STYLES[take.style]
        emotion = float(np.clip(delivery.expression + (take.intensity-50)*.006, .05, .9))
        self.mx.random.seed(seed)
        clips = []
        for i, chunk in enumerate(chunks):
            progress(round(15+80*i/len(chunks)), f'Rendering part {i+1} of {len(chunks)}')
            # Limit runaway generations and retry suspect lengths at a lower temperature.
            seconds = max(len(chunk.text)/16, len(chunk.text.split())/3.5)
            limit = min(550, max(95, int(25*(seconds*1.8+1.8))))
            for attempt in range(2):
                output = next(self.model.generate(
                    text=chunk.text, conds=conds, exaggeration=emotion, lang_code='hi',
                    temperature=delivery.temperature - attempt*.08, cfg_weight=.48,
                    max_new_tokens=limit, repetition_penalty=1.2, min_p=.05, verbose=False,
                ))
                try:
                    samples = trim(np.array(output.audio))
                    duration = len(samples)/RATE
                    if duration < seconds*.47 or duration > (limit-3)/25:
                        raise ValueError('Unexpected speech duration')
                    break
                except ValueError as exc:
                    if attempt:
                        raise RuntimeError(f'Could not voice part {i+1}. Try shorter sentences.') from exc
                    progress(round(15+80*i/len(chunks)), f'Retrying part {i+1} of {len(chunks)}')
            clips.append((samples, chunk.gap))
        progress(96, 'Preparing WAV and MP3')
        return stitch(clips, take.speed, arjun=take.voice == 'arjun')


def render(take, directory: Path, seed=None):
    progress(3, 'Starting the local voice engine')
    seed = secrets.randbits(31) if seed is None else seed
    samples = Synthesizer().generate(take, seed)
    write_audio(directory, samples)
    data = dict(id=directory.name, created=int(time.time()), duration=len(samples)/RATE,
                seed=seed, **take.model_dump())
    # Metadata is the commit marker. No partially written recordings appear in history.
    meta = directory / 'take.tmp'
    meta.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    meta.replace(directory / 'take.json')


if __name__ == '__main__':
    render(Take.model_validate_json(sys.stdin.read()), Path(sys.argv[1]))

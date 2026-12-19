from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf
from pydantic import ValidationError

import server
from speech import trim, waveform, stitch, write_audio
from studio import EXAMPLE, VOICES, RATE, STYLES, Take, phrases, reference


class ScriptTests(unittest.TestCase):
    def test_example(self):
        result = phrases(Take(text=EXAMPLE))
        self.assertEqual(len(result), 4)
        self.assertTrue(result[0].text.endswith('?'))
        self.assertTrue(result[-1].text.endswith('.'))
        self.assertGreater(result[0].gap, result[-2].gap)

    def test_long_script_and_words(self):
        sentence = 'मेरी एक कहानी, जिसकी शुरुआत हुई थी पिछले शनिवार को ' * 48
        pieces = phrases(Take(text=sentence))
        self.assertTrue(all(len(chunk.text) <= 175 for chunk in pieces))
        self.assertEqual(' '.join(chunk.text for chunk in pieces), sentence.strip())

    def test_reject_invalid(self):
        for item in [{'text':' '}, {'text':'!!!'}, {'text':'a'*201}, {'voice':'something'},
                     {'speed':5}, {'text':'x ' * 3000}, {'style':'/tmp/file'}, {'seed':11}]:
            with self.assertRaises(ValidationError):
                Take.model_validate({'text':'hello', **item})

    def test_roman_sample(self):
        spoken = Take(text='Bas is Sunday thoda time nikal lena. Ek mehngi watch sochi thi.').spoken()
        self.assertEqual(spoken, 'बस इस Sunday थोड़ा time निकाल लेना. एक महँगी watch सोची थी.')

    def test_literal_mode(self):
        self.assertEqual(Take(text='abc 1.25',mode='literal').spoken(),'abc 1.25')
        self.assertEqual(phrases(Take(text='abcd 1.25',mode='literal'))[0].text,'abcd 1.25')

    def test_references(self):
        self.assertEqual(len({reference('arjun',s) for s in STYLES}), 4)
        for voice in VOICES:
            for style in STYLES:
                self.assertTrue(reference(voice,style).exists())
        for style, profile in STYLES.items():
            wav = waveform(reference('arjun',style), RATE)
            self.assertTrue(25 < len(wav)/RATE < 29)
            k = int(profile.prompt_end*RATE)
            self.assertLess(wav[k-300:k+300].std(), .005)

    def test_trim(self):
        y = np.pad(np.ones(20000, dtype='float32')*.08, 12000)
        cleaned = trim(y)
        self.assertTrue(20000 < len(cleaned) < 24000)
        for bad in (y*0, y*float('nan'), y[:1200]):
            with self.assertRaises(ValueError):
                trim(bad)

    def test_encoder_speed_pitch(self):
        t = np.arange(RATE)/RATE
        y = np.sin(2*np.pi*440*t)*.2
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            for speed in (.8, 1., 1.3):
                samples = stitch([(y,.32), (y,.32)], speed)
                self.assertAlmostEqual(len(samples)/RATE, 2.235/speed+.12, delta=.06)
                self.assertLessEqual(abs(samples).max(), .951)
                spectrum = np.fft.rfft(samples)
                self.assertAlmostEqual(np.abs(spectrum).argmax()*RATE/len(samples),440,delta=2)
                write_audio(folder,samples)
                for fmt in ('mp3','wav'):
                    info=sf.info(folder/('audio.'+fmt))
                    self.assertEqual(info.samplerate,RATE)
                    self.assertAlmostEqual(info.duration,len(samples)/RATE,delta=.05)


class ServerTests(unittest.IsolatedAsyncioTestCase):
    async def test_take_isolation(self):
        for key in ['../static','..','something','/tmp','1'*31]:
            with self.assertRaises(server.HTTPException):
                server.directory(key)
        with tempfile.TemporaryDirectory() as temp, patch.object(server, 'TAKES', Path(temp)):
            item = Path(temp)/('f'*32)
            item.mkdir()
            self.assertEqual(await server.history(),[])
            (item/'take.json').write_text('{"id":"test","created":1}')
            self.assertEqual((await server.history())[0]['id'], 'test')
            await server.delete(item.name)
            self.assertFalse(item.exists())

    async def test_queue(self):
        with patch.object(server, 'active', 'other'):
            with self.assertRaises(server.HTTPException) as cm:
                await server.generate(Take(text='यह एक टेस्ट है।'))
            self.assertEqual(cm.exception.status_code,409)


if __name__ == '__main__':
    unittest.main()

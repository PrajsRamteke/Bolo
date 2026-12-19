# Bolo

A Hindi and Hinglish voiceover studio for this Apple silicon Mac.

## Open the studio

Double-click **Bolo.command**. It opens [the local webpage](http://127.0.0.1:7864/) and reuses the server if it's already running. Keep the Terminal window open. To stop a server you started, press Control-C in its window.

1. Click **New script** and paste your text. You can also click **Import** to load a UTF-8 text or Markdown file. The editor accepts up to 5,000 characters per take.
2. Click **Hinglish** to check how Roman Hindi and numbers are read. For names, unfamiliar words or ambiguous English, type the spoken spelling in Devanagari. Applying a manual correction updates the script and switches to **As written**. Pronunciation conversion uses an offline dictionary, so it won't recognize every spelling.
3. Click a voice's name to select it. The small play button auditions its source recording. Click **Storytelling** to change delivery, expression, and sentence pauses. The speed menu changes tempo while preserving pitch.
4. Click **Generate speech** or press Command-Enter. You can cancel a long render. The current draft stays editable while a take renders.
5. Play the result, compare it with **Hear reference**, then choose MP3 or WAV and click **Download**. **History** keeps successful takes and the scripts and settings that produced them. Click **Edit** to load one as a new draft.

## Matching Arjun

The app uses the four supplied clips to estimate speaker identity. Each style uses a different excerpt to guide delivery.

| Delivery | Original clip |
| --- | --- |
| Storytelling | Business offer |
| Conversational | Office resignation |
| Reflective | Old messages |
| Heartfelt | Railway ticket |

The model generates new audio. An exact match to a reference performance is not guaranteed. Check important words by ear. Short paragraphs with sentence punctuation give you more control. Pauses are approximate. Within an individual phrase, the model decides timing. Another take will have natural variation.

## Files and privacy

* Recordings are kept in `recordings/<id>/` as 24 kHz mono WAV, MP3, and a JSON file containing the script and settings. Deleting a recording in History removes those three local files. Downloads saved elsewhere stay intact.
* The current script is saved in browser storage for this address. The four original MP3s were copied to `references/arjun/` so the app can run independently of Downloads. The extra voices are synthetic. See [their sources](references/extras/README.md). The portraits are fictional.
* Speech runs locally through MLX. The server listens on the loopback interface only. Other software running on this Mac may be able to reach it. Do not expose it to the internet. No ElevenLabs account or API key is used. Use voices you have permission to use.

## Setup and maintenance

A fresh install needs Apple silicon, a Metal-capable macOS session, Python 3.12 via uv, and FFmpeg on PATH. The launcher creates the local environment and downloads the models on first use.

The four original Arjun MP3s stay local. Before using Arjun or running the full test suite on a new clone, copy `references/arjun/` from the original Mac. It contains `business.mp3`, `office.mp3`, `relationship.mp3`, and `station.mp3`. The other four voices include their reference files. The local `sample/` folder and personal `recordings/` history are also excluded from Git.

Run these commands from the project folder if rebuilding manually.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.lock
.venv/bin/python download_models.py
.venv/bin/python -m unittest discover -s tests
.venv/bin/python server.py
```

The installer only downloads missing models and verifies the two large files against pinned SHA-256 digests. Run it again to resume interrupted downloads. If the engine stops, open the Terminal output for diagnostics. Only one generation can run at a time. The speech worker exits after each take to release GPU memory.

Bolo uses [Chatterbox Multilingual V3](https://github.com/resemble-ai/chatterbox), [MLX Audio](https://github.com/Blaizzy/mlx-audio), the [8-bit MLX conversion](https://huggingface.co/roman220220/chatterbox-multilingual-v3-mlx-8bit), and the [FP16 S3 tokenizer](https://huggingface.co/aufklarer/Chatterbox-Multilingual-hi-MLX-fp16). The model license is in `models/voice/LICENSE`. DM Sans and Noto Sans Devanagari are stored with their licenses in `static/fonts/`.

## Listen to the examples

On the original Mac, the app opens with a 13-second story about a first salary. For a longer listen, try [Lunch break](examples/Arjun-Lunch-break.mp3). It is an original 26-second narration in the Storytelling style. Import [its script](examples/Lunch-break.txt) to make a new take. Both examples used the default Arjun settings with seed 45.

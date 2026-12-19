# Bolo

Bolo is a local Hindi and Hinglish voiceover studio for Apple silicon Macs. Paste or import a script, check how Roman Hindi will be pronounced, pick a voice and delivery style, and render speech on your own machine with MLX. No cloud account or API key is used.

![Bolo voice studio with a Hinglish script in the editor, the Arjun voice selected from five voices, Reflective delivery at 1.2× speed, and a 27-second generated take in the audio player](docs/screenshots/studio.png)

*The Studio: script editor, voice list, delivery and speed controls, and the generated-audio player.*

## Contents

- [Requirements](#requirements)
- [Quick start](#quick-start)
- [Using the studio](#using-the-studio)
- [Pronunciation](#pronunciation)
- [History](#history)
- [Matching Arjun](#matching-arjun)
- [Files and privacy](#files-and-privacy)
- [Manual setup and tests](#manual-setup-and-tests)
- [Examples](#examples)
- [Credits](#credits)

## Requirements

- A Mac with Apple silicon and a Metal-capable macOS session
- [uv](https://docs.astral.sh/uv/) (used to create a Python 3.12 environment)
- FFmpeg on `PATH`

The launcher creates the local environment and downloads the models on first use.

## Quick start

Double-click **Bolo.command**. It opens [the local webpage](http://127.0.0.1:7864/) and reuses the server if it's already running. Keep the Terminal window open while you use the studio. To stop a server you started, press Control-C in its window.

## Using the studio

1. Click **New script** and paste your text, or click **Import** to load a UTF-8 text or Markdown file. The editor accepts up to 5,000 characters per take.
2. Click **Hinglish** to check how Roman Hindi and numbers will be read (see [Pronunciation](#pronunciation)).
3. Click a voice's name to select it. The small play button auditions its source recording. Click the delivery menu (for example **Storytelling**) to change delivery, expression, and sentence pauses. The speed menu changes tempo while preserving pitch.
4. Click **Generate speech** or press Command-Enter. You can cancel a long render. The current draft stays editable while a take renders.
5. Play the result, compare it with **Hear reference**, then choose MP3 or WAV and click **Download**.

## Pronunciation

![Pronunciation dialog over the studio, set to "Hinglish · Detect Roman Hindi", showing the script with Roman Hindi words converted to Devanagari while English words such as "kidnapping" and "phone" stay in Latin script, with Cancel and Apply buttons](docs/screenshots/pronunciation.png)

*The Pronunciation dialog shows the text Bolo will read and lets you correct it before generating.*

The dialog converts Roman Hindi to Devanagari for the speech model. For names, unfamiliar words, or ambiguous English, type the spoken spelling in Devanagari. Applying a manual correction updates the script and switches the mode to **As written**. Conversion uses an offline dictionary, so it won't recognize every spelling.

## History

![History page listing two saved Arjun recordings in the Reflective style, each with its script preview, duration, timestamp, and Edit, Download, and Delete actions, above the generated-audio player](docs/screenshots/history.png)

*History keeps each successful take together with the script and settings that produced it.*

From **History** you can play, download, search, or delete past takes. Click **Edit** to load one as a new draft.

## Matching Arjun

The app uses four supplied clips to estimate Arjun's speaker identity. Each delivery style uses a different excerpt to guide delivery.

| Delivery | Original clip |
| --- | --- |
| Storytelling | Business offer |
| Conversational | Office resignation |
| Reflective | Old messages |
| Heartfelt | Railway ticket |

The model generates new audio, so an exact match to a reference performance is not guaranteed. Check important words by ear. Short paragraphs with sentence punctuation give you more control. Pauses are approximate: within an individual phrase, the model decides timing. Each take will vary naturally.

## Files and privacy

- Recordings are kept in `recordings/<id>/` as 24 kHz mono WAV, MP3, and a JSON file containing the script and settings. Deleting a recording in History removes those three local files. Downloads saved elsewhere stay intact.
- The current script is saved in browser storage for this address.
- The four original Arjun MP3s live in `references/arjun/` so the app can run independently of Downloads. The extra voices are synthetic; see [their sources](references/extras/README.md). The portraits are fictional.
- Speech runs locally through MLX. The server listens on the loopback interface only, but other software running on this Mac may be able to reach it. Do not expose it to the internet. Use voices you have permission to use.
- Model weights, the local environment, `sample/`, `recordings/`, and the original Arjun clips are excluded from Git.

## Manual setup and tests

The four original Arjun MP3s stay local. Before using Arjun or running the full test suite on a new clone, copy `references/arjun/` from the original Mac. It contains `business.mp3`, `office.mp3`, `relationship.mp3`, and `station.mp3`. The other four voices include their reference files.

To rebuild manually, run these commands from the project folder:

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.lock
.venv/bin/python download_models.py
.venv/bin/python -m unittest discover -s tests
.venv/bin/python server.py
```

The installer only downloads missing models and verifies the two large files against pinned SHA-256 digests. Run it again to resume interrupted downloads.

Operational notes:

- Only one generation can run at a time.
- The speech worker exits after each take to release GPU memory.
- If the engine stops, check the Terminal output for diagnostics.

## Examples

On the original Mac, the app opens with a 13-second story about a first salary. For a longer listen, try [Lunch break](examples/Arjun-Lunch-break.mp3), an original 26-second narration in the Storytelling style. Import [its script](examples/Lunch-break.txt) to make a new take. Both examples used the default Arjun settings with seed 45.

## Credits

Bolo uses [Chatterbox Multilingual V3](https://github.com/resemble-ai/chatterbox), [MLX Audio](https://github.com/Blaizzy/mlx-audio), the [8-bit MLX conversion](https://huggingface.co/roman220220/chatterbox-multilingual-v3-mlx-8bit), and the [FP16 S3 tokenizer](https://huggingface.co/aufklarer/Chatterbox-Multilingual-hi-MLX-fp16). The model license is in `models/voice/LICENSE` after the models are downloaded. DM Sans and Noto Sans Devanagari are stored with their licenses in `static/fonts/`.

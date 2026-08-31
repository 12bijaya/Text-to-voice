# Nepali Text to Speech

Offline Nepali text-to-speech web app. Type Nepali text — Devanagari or
romanized ("kasto chha") — pick a voice and mood, get back
playable/downloadable MP3 speech. No internet needed at runtime, no data
leaves the machine.

## How it works

Meta's MMS-TTS and Coqui's XTTS (the usual go-to offline TTS models) do not
support Nepali. This app instead runs three community-trained
single-speaker checkpoints:

- **Female (उन्नत / natural, default)** — [`waglesameer5/nepali-tts-v1`](https://huggingface.co/waglesameer5/nepali-tts-v1),
  a FastPitch + Nepali-trained HiFiGAN pair trained on 65.7h of studio
  speech (OpenSLR 43+143+54), run through `coqui-tts`'s `Synthesizer`.
  Clearer pronunciation than the base voice, especially on longer/less
  common words, at the cost of being slower and GPU-hungrier.
- **Female (छिटो / fast)** — [`Dragneel/nepali-vits-tts`](https://huggingface.co/Dragneel/nepali-vits-tts)
  (OpenSLR 43, ~3h studio speech), run through the original
  [jaywalnut310/vits](https://github.com/jaywalnut310/vits) reference
  architecture, vendored under `vendor/vits/`. Faster, noticeably more
  synthetic-sounding.
- **Male** — [`atul10/nepali_male_v1`](https://huggingface.co/atul10/nepali_male_v1),
  a standard Hugging Face `transformers` VITS checkpoint, loaded directly
  with no vendored code.

None of these are studio/human quality — they're small single-speaker
checkpoints, so some mispronunciation on uncommon words is expected (verified
by round-tripping generated audio through Whisper ASR during development).
There is no trained "emotional" Nepali TTS model (offline or cloud, as of
writing). The **mood** picker is an approximation: it pushes each voice's own
speed/expressiveness parameters and applies a pitch shift + gain in
post-processing (via ffmpeg's `rubberband` filter). It changes how a line
feels, but it is not real emotional prosody.

**Romanized input**: text with no Devanagari characters at all is run through
[`nepali-unicode-converter`](https://pypi.org/project/nepali-unicode-converter/)
before synthesis. It follows the same phonetic convention as most Nepali
Unicode typing tools — doubled consonants distinguish aspirated/retroflex
sounds (`cha`→च vs `chha`→छ), doubled or `aa`-suffixed vowels mark long
vowels (`nepali`→wrong, `nepaalee`/`nepali` with the convention followed→
correct). Loosely-spelled casual text will transliterate imperfectly, same
as any such tool.

**Pauses**: the Nepali text cleaners strip `।`/`,` down to plain whitespace
before the model ever sees them, so nothing is naturally paced. Text is
instead split at every comma and sentence-ender, each piece synthesized
separately, and stitched back together with an explicit ~1s silence gap
(`tts_engine/chunking.py`) — this also keeps long scripts from being fed to
the model in one long, out-of-distribution shot.

## Setup

Requires `ffmpeg` built with `libmp3lame` and `librubberband` (check with
`ffmpeg -filters | grep rubberband`) — used for MP3 encoding and the mood
pitch/gain effects.

Use a dedicated venv — `coqui-tts` needs `transformers<5`, which is older
than you'd otherwise want, and this keeps it off any other Python
environment on the machine:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128  # or cpu, see requirements.txt

bash scripts/setup_model.sh   # clones vits, builds its Cython extension, downloads both female checkpoints (~2GB total)
```

The male voice downloads automatically (~150MB, cached under
`~/.cache/huggingface`) the first time the app runs.

## Run

```bash
.venv/bin/python3 app.py
```

Then open http://127.0.0.1:5000.

## Layout

- `app.py` — Flask app (`/` UI, `POST /synthesize` → MP3 bytes)
- `tts_engine/voice_female_natural.py` — FastPitch+HiFiGAN voice via `coqui-tts`
- `tts_engine/voice_female.py` — base voice: vendored VITS + downloaded checkpoint
- `tts_engine/voice_male.py` — male voice: `transformers.VitsModel`
- `tts_engine/transliterate.py` — romanized-Nepali → Devanagari
- `tts_engine/chunking.py` — splits text at punctuation, tracks the pause each piece needs
- `tts_engine/sanitize.py` — normalizes ellipses/dashes/smart quotes the models weren't trained on
- `tts_engine/moods.py` — mood presets (speed/noise-scale + pitch/gain)
- `vendor/vits/` — vendored VITS model code (not modified)
- `models/nepali-vits-tts/`, `models/nepali-fastpitch-v1/` — downloaded checkpoints + glue code
- `templates/`, `static/` — the web UI

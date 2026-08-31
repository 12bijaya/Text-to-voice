import io
import subprocess
import threading

import numpy as np
from flask import Flask, render_template, request, send_file, jsonify

from tts_engine import voice_english, voice_female, voice_female_natural, voice_male
from tts_engine.chunking import split_with_pauses
from tts_engine.language_route import split_by_language
from tts_engine.moods import MOODS, DEFAULT_MOOD
from tts_engine.sanitize import sanitize_text, strip_unsupported
from tts_engine.transliterate import to_devanagari

app = Flask(__name__)

# Generous ceiling (comfortably covers 50k+ words) -- purely a safety valve
# against accidental multi-megabyte pastes, not a realistic "how much can
# this actually synthesize quickly" number. Long text is chunked below, so
# it works, but a script this long will take real wall-clock time to render
# since every sentence is a real neural inference, not instant.
MAX_CHARS = 200_000

VOICES = {
    "female": voice_female,
    "female_natural": voice_female_natural,
    "male": voice_male,
}

# All pieces get resampled to this rate before concatenation -- a segment
# can mix a Nepali voice (22050Hz) with the English voice (16000Hz) when
# genuine English words are detected, and those can't just be concatenated
# at different rates without distorting pitch/speed.
TARGET_SR = 22050

# Silence between two runs *within* the same comma/danda-bounded segment
# (e.g. a language switch mid-sentence) -- shorter than the ~1s pause
# chunking.py inserts at actual punctuation.
INTRA_SEGMENT_PAUSE = 0.15


def _resample(audio, sample_rate, target_sr=TARGET_SR):
    if sample_rate == target_sr:
        return audio
    proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "f32le", "-ar", str(sample_rate), "-ac", "1", "-i", "pipe:0",
            "-ar", str(target_sr), "-f", "f32le", "pipe:1",
        ],
        input=audio.tobytes(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return np.frombuffer(proc.stdout, dtype=np.float32)


def _render_to_mp3(audio, sample_rate, pitch_semitones, gain_db):
    """Apply mood pitch/gain post-processing and encode to MP3, via ffmpeg."""
    pitch_scale = 2 ** (pitch_semitones / 12)
    # formant=shifted (not preserved): a higher pitch should sound like a
    # genuinely smaller/higher voice, not an adult voice artificially bent
    # upward -- the latter is what read as strained/nervous rather than cute.
    filters = f"rubberband=pitch={pitch_scale}:formant=shifted,volume={gain_db}dB"
    proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "f32le", "-ar", str(sample_rate), "-ac", "1", "-i", "pipe:0",
            "-af", filters,
            "-codec:a", "libmp3lame", "-qscale:a", "2",
            "-f", "mp3", "pipe:1",
        ],
        input=audio.tobytes(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return proc.stdout


@app.route("/")
def index():
    return render_template("index.html", moods=MOODS, default_mood=DEFAULT_MOOD)


@app.route("/synthesize", methods=["POST"])
def synthesize_route():
    text = (request.form.get("text") or "").strip()
    text = sanitize_text(text)
    voice_key = request.form.get("voice", "female")
    mood_key = request.form.get("mood", DEFAULT_MOOD)

    if not text:
        return jsonify({"error": "Please enter some Nepali text."}), 400
    if len(text) > MAX_CHARS:
        return jsonify({"error": f"Text is too long (max {MAX_CHARS} characters)."}), 400
    if voice_key not in VOICES:
        return jsonify({"error": "Unknown voice."}), 400
    if mood_key not in MOODS:
        return jsonify({"error": "Unknown mood."}), 400

    voice = VOICES[voice_key]
    mood = MOODS[mood_key]
    voice_params = mood[voice_key]
    english_params = mood["english"]

    segments = split_with_pauses(text)
    if not segments:
        return jsonify({"error": "Please enter some Nepali text."}), 400

    try:
        pieces = []  # (audio, pause_after_seconds)
        for segment_text, segment_pause in segments:
            runs = split_by_language(segment_text)
            for i, (run_text, lang) in enumerate(runs):
                if lang == "en":
                    run_audio, run_sr = voice_english.synthesize(run_text, **english_params)
                else:
                    ne_text = strip_unsupported(to_devanagari(run_text))
                    if not ne_text.strip():
                        continue
                    run_audio, run_sr = voice.synthesize(ne_text, **voice_params)

                run_audio = _resample(run_audio, run_sr)
                pause = segment_pause if i == len(runs) - 1 else INTRA_SEGMENT_PAUSE
                pieces.append((run_audio, pause))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    if not pieces:
        return jsonify({"error": "Please enter some Nepali text."}), 400
    elif len(pieces) == 1:
        audio = pieces[0][0]
    else:
        parts = []
        for i, (piece_audio, pause_after) in enumerate(pieces):
            parts.append(piece_audio)
            if i < len(pieces) - 1:
                parts.append(np.zeros(int(pause_after * TARGET_SR), dtype=np.float32))
        audio = np.concatenate(parts)

    try:
        mp3_bytes = _render_to_mp3(audio, TARGET_SR, mood["pitch_semitones"], mood["gain_db"])
    except subprocess.CalledProcessError as e:
        app.logger.error("ffmpeg render failed: %s", e.stderr.decode(errors="replace"))
        return jsonify({"error": "Failed to encode audio."}), 500

    buffer = io.BytesIO(mp3_bytes)
    return send_file(buffer, mimetype="audio/mpeg", download_name="speech.mp3")


def _warm_up():
    all_voices = dict(VOICES, english=voice_english)
    for name, voice in all_voices.items():
        try:
            voice.load_model()
            print(f" * Nepali TTS voice '{name}' loaded and ready.")
        except Exception as e:
            print(f" ! Failed to load Nepali TTS voice '{name}': {e}")


if __name__ == "__main__":
    threading.Thread(target=_warm_up, daemon=True).start()
    app.run(host="127.0.0.1", port=5000, debug=False)

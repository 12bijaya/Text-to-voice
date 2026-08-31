"""Higher-quality Nepali female voice: FastPitch + a Nepali-trained HiFiGAN
vocoder (waglesameer5/nepali-tts-v1, OpenSLR 43 + SLR143 + SLR54, 65.7h of
single-speaker studio audio -- about 22x the data behind the base VITS
voice), run through coqui-tts's Synthesizer.
"""
import json
import os
import tempfile
import threading

import numpy as np
import torch

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models", "nepali-fastpitch-v1")

SPEAKER_NAME = "Binisha"

_lock = threading.Lock()
_synthesizer = None


def _runtime_config_path():
    """The checkpoint's config.json has the original training machine's
    absolute paths baked in (speakers_file, output_path, dataset path).
    Rewrite them to point at our local files before loading.
    """
    config_path = os.path.join(MODEL_DIR, "nepali-v1-fastpitch-config.json")
    speakers_path = os.path.join(MODEL_DIR, "nepali-v1-fastpitch-speakers.pth")

    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    # The checkpoint was trained under an older coqui-tts fork where the
    # model registry name was "fastpitch"; the current coqui-tts package
    # looks up TTS.tts.configs.fast_pitch_config (FastPitchConfig), so the
    # unmodified string 404s the config lookup.
    if config.get("model") == "fastpitch":
        config["model"] = "fast_pitch"

    config["speakers_file"] = speakers_path
    config.setdefault("model_args", {})["speakers_file"] = speakers_path
    config["output_path"] = tempfile.gettempdir()
    config["phoneme_cache_path"] = os.path.join(tempfile.gettempdir(), "nepali_fastpitch_phoneme_cache")
    for dataset in config.get("datasets", []):
        dataset["path"] = tempfile.gettempdir()

    out_path = os.path.join(tempfile.gettempdir(), "nepali-v1-fastpitch-config.runtime.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    return out_path


def load_model():
    global _synthesizer
    with _lock:
        if _synthesizer is not None:
            return _synthesizer

        from TTS.utils.synthesizer import Synthesizer

        tts_config = _runtime_config_path()
        _synthesizer = Synthesizer(
            tts_checkpoint=os.path.join(MODEL_DIR, "nepali-v1-fastpitch-checkpoint_1670000.pth"),
            tts_config_path=tts_config,
            tts_speakers_file=os.path.join(MODEL_DIR, "nepali-v1-fastpitch-speakers.pth"),
            vocoder_checkpoint=os.path.join(MODEL_DIR, "nepali-v1-hifigan-best_model.pth"),
            vocoder_config=os.path.join(MODEL_DIR, "nepali-v1-hifigan-config.json"),
            use_cuda=torch.cuda.is_available(),
        )
        return _synthesizer


def synthesize(text: str, length_scale: float = 1.0):
    """Returns (waveform: np.float32 array in [-1, 1], sample_rate: int).

    Only speed (length_scale) is exposed for mood control -- FastPitch here
    has no noise-scale equivalent to VITS since it's a deterministic
    duration/pitch predictor, not a stochastic one.
    """
    text = text.strip()
    if not text:
        raise ValueError("Text is empty.")

    synthesizer = load_model()
    synthesizer.tts_config.model_args.length_scale = length_scale

    wav = synthesizer.tts(text=text, speaker_name=SPEAKER_NAME)
    audio = np.asarray(wav, dtype=np.float32)

    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak <= 1e-8:
        raise ValueError("The model produced empty/silent audio for this text.")
    audio = np.clip(audio, -1.0, 1.0)

    return audio, synthesizer.tts_config.audio["sample_rate"]

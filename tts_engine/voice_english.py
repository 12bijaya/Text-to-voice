"""English voice for words genuinely in English (tech terms, brand names)
embedded in otherwise-Nepali text -- see tts_engine/language_route.py.
facebook/mms-tts-eng, a standard ungated transformers VitsModel.
"""
import threading

import numpy as np
import torch
from transformers import AutoTokenizer, VitsModel

MODEL_ID = "facebook/mms-tts-eng"

_lock = threading.Lock()
_model = None
_tokenizer = None


def load_model():
    global _model, _tokenizer
    with _lock:
        if _model is not None:
            return _model, _tokenizer

        model = VitsModel.from_pretrained(MODEL_ID)
        model.eval()
        tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

        _model = model
        _tokenizer = tokenizer
        return _model, _tokenizer


def synthesize(text: str, speaking_rate: float = 1.0):
    """Returns (waveform: np.float32 array in [-1, 1], sample_rate: int)."""
    text = text.strip()
    if not text:
        raise ValueError("Text is empty.")

    model, tokenizer = load_model()

    inputs = tokenizer(text, return_tensors="pt")
    if inputs["input_ids"].shape[-1] == 0:
        raise ValueError("Text contains no characters supported by the English voice model.")

    model.speaking_rate = speaking_rate
    # Lower than the VITS default (0.667/0.8): mms-tts-eng's stochastic
    # duration predictor is noticeably less reliable on short/isolated
    # words -- verified via ASR round-trip during development -- and a
    # more deterministic pass measurably helps some of those cases (not
    # all; this is a real model-quality ceiling, not fully fixable here).
    model.noise_scale = 0.1
    model.noise_scale_duration = 0.1

    with torch.no_grad():
        waveform = model(**inputs).waveform[0].cpu().numpy()

    audio = np.clip(waveform, -1.0, 1.0).astype(np.float32)
    return audio, model.config.sampling_rate

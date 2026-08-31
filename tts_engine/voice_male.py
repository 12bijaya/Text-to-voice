"""Offline Nepali text-to-speech using the atul10/nepali_male_v1 VITS
checkpoint via Hugging Face transformers (a standard VitsModel, so no
vendored code is needed for this voice).
"""
import threading

import numpy as np
import torch
from transformers import AutoTokenizer, VitsModel

MODEL_ID = "atul10/nepali_male_v1"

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


def synthesize(
    text: str,
    speaking_rate: float = 1.0,
    noise_scale: float = 0.667,
    noise_scale_duration: float = 0.8,
):
    """Returns (waveform: np.float32 array in [-1, 1], sample_rate: int)."""
    text = text.strip()
    if not text:
        raise ValueError("Text is empty.")

    model, tokenizer = load_model()

    inputs = tokenizer(text, return_tensors="pt")
    if inputs["input_ids"].shape[-1] == 0:
        raise ValueError("Text contains no characters supported by the Nepali voice model.")

    model.noise_scale = noise_scale
    model.noise_scale_duration = noise_scale_duration
    model.speaking_rate = speaking_rate

    with torch.no_grad():
        waveform = model(**inputs).waveform[0].cpu().numpy()

    audio = np.clip(waveform, -1.0, 1.0).astype(np.float32)
    return audio, model.config.sampling_rate

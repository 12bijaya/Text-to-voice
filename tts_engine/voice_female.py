"""Offline Nepali text-to-speech using a community VITS checkpoint
(Dragneel/nepali-vits-tts) run through the jaywalnut310/vits reference
architecture, vendored under vendor/vits/.
"""
import json
import os
import sys
import threading

import numpy as np
import torch

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VITS_DIR = os.path.join(BASE_DIR, "vendor", "vits")
MODEL_DIR = os.path.join(BASE_DIR, "models", "nepali-vits-tts")

if VITS_DIR not in sys.path:
    sys.path.insert(0, VITS_DIR)
if MODEL_DIR not in sys.path:
    sys.path.insert(0, MODEL_DIR)

import commons  # noqa: E402  (from vendor/vits)
from models import SynthesizerTrn  # noqa: E402  (from vendor/vits)

from nepali_cleaners import nepali_cleaners  # noqa: E402  (from models/nepali-vits-tts)
from nepali_symbols import symbols  # noqa: E402  (from models/nepali-vits-tts)

_SYMBOL_TO_ID = {s: i for i, s in enumerate(symbols)}

_lock = threading.Lock()
_model = None
_hparams = None


class HParams:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            if isinstance(v, dict):
                v = HParams(**v)
            setattr(self, k, v)

    def __getitem__(self, key):
        return getattr(self, key)


def _text_to_sequence(text: str):
    cleaned = nepali_cleaners(text)
    missing = sorted({c for c in cleaned if c not in _SYMBOL_TO_ID})
    if missing:
        raise ValueError(
            "Text contains characters unsupported by the Nepali voice model: "
            + " ".join(repr(c) for c in missing)
        )
    return [_SYMBOL_TO_ID[c] for c in cleaned]


def load_model():
    global _model, _hparams
    with _lock:
        if _model is not None:
            return _model, _hparams

        config_path = os.path.join(MODEL_DIR, "nepali_base.json")
        with open(config_path, "r", encoding="utf-8") as f:
            hparams = HParams(**json.load(f))

        model = SynthesizerTrn(
            len(symbols),
            hparams.data.filter_length // 2 + 1,
            hparams.train.segment_size // hparams.data.hop_length,
            **hparams.model.__dict__,
        )
        model.eval()

        checkpoint_path = os.path.join(MODEL_DIR, "G_100000.pth")
        checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
        model.load_state_dict(checkpoint["model"])

        _model = model
        _hparams = hparams
        return _model, _hparams


def synthesize(text: str, noise_scale: float = 0.667, noise_scale_w: float = 0.8, length_scale: float = 1.0):
    """Returns (waveform: np.float32 array in [-1, 1], sample_rate: int)."""
    text = text.strip()
    if not text:
        raise ValueError("Text is empty.")

    model, hparams = load_model()

    seq = _text_to_sequence(text)
    if hparams.data.add_blank:
        seq = commons.intersperse(seq, 0)

    x = torch.LongTensor(seq).unsqueeze(0)
    x_lengths = torch.LongTensor([len(seq)])

    with torch.no_grad():
        audio = model.infer(
            x,
            x_lengths,
            noise_scale=noise_scale,
            noise_scale_w=noise_scale_w,
            length_scale=length_scale,
        )[0][0, 0].cpu().numpy()

    audio = np.clip(audio, -1.0, 1.0).astype(np.float32)
    return audio, hparams.data.sampling_rate

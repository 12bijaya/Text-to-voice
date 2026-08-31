"""Mood presets.

Nepali has no trained "emotional TTS" model (offline or cloud). These
presets are an approximation: they push each VITS voice's own
speed/expressiveness knobs, then apply a pitch shift and gain in
post-processing. It changes how the line *feels* -- faster/higher for
happy, slower/lower for sad -- but it is not real emotional prosody.
"""

MOODS = {
    "neutral": {
        "label": "स्वाभाविक",
        "female": dict(length_scale=1.00, noise_scale=0.667, noise_scale_w=0.80),
        "male": dict(speaking_rate=1.00, noise_scale=0.667, noise_scale_duration=0.80),
        "female_natural": dict(length_scale=1.00),
        "english": dict(speaking_rate=1.00),
        "pitch_semitones": 0.0,
        "gain_db": 0.0,
    },
    "cute": {
        "label": "प्यारो",
        "female": dict(length_scale=0.97, noise_scale=0.75, noise_scale_w=0.85),
        "male": dict(speaking_rate=1.03, noise_scale=0.75, noise_scale_duration=0.85),
        "female_natural": dict(length_scale=0.97),
        "english": dict(speaking_rate=1.03),
        "pitch_semitones": 2.5,
        "gain_db": 0.5,
    },
    "energetic": {
        "label": "ऊर्जावान",
        "female": dict(length_scale=0.82, noise_scale=0.90, noise_scale_w=0.95),
        "male": dict(speaking_rate=1.20, noise_scale=0.90, noise_scale_duration=0.95),
        "female_natural": dict(length_scale=0.82),
        "english": dict(speaking_rate=1.20),
        "pitch_semitones": 1.2,
        "gain_db": 2.5,
    },
    "happy": {
        "label": "खुशी",
        "female": dict(length_scale=0.88, noise_scale=0.85, noise_scale_w=0.90),
        "male": dict(speaking_rate=1.15, noise_scale=0.85, noise_scale_duration=0.90),
        "female_natural": dict(length_scale=0.88),
        "english": dict(speaking_rate=1.15),
        "pitch_semitones": 1.5,
        "gain_db": 1.5,
    },
    "sad": {
        "label": "दुःखी",
        "female": dict(length_scale=1.25, noise_scale=0.45, noise_scale_w=0.60),
        "male": dict(speaking_rate=0.82, noise_scale=0.45, noise_scale_duration=0.60),
        "female_natural": dict(length_scale=1.25),
        "english": dict(speaking_rate=0.82),
        "pitch_semitones": -2.0,
        "gain_db": -2.0,
    },
    "calm": {
        "label": "शान्त",
        "female": dict(length_scale=1.10, noise_scale=0.50, noise_scale_w=0.65),
        "male": dict(speaking_rate=0.92, noise_scale=0.50, noise_scale_duration=0.65),
        "female_natural": dict(length_scale=1.10),
        "english": dict(speaking_rate=0.92),
        "pitch_semitones": -0.5,
        "gain_db": -1.0,
    },
    "angry": {
        "label": "रिसाएको",
        "female": dict(length_scale=0.85, noise_scale=0.90, noise_scale_w=1.00),
        "male": dict(speaking_rate=1.20, noise_scale=0.90, noise_scale_duration=1.00),
        "female_natural": dict(length_scale=0.85),
        "english": dict(speaking_rate=1.20),
        "pitch_semitones": 1.0,
        "gain_db": 2.5,
    },
}

DEFAULT_MOOD = "cute"

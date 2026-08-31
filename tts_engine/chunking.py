"""Splits text into model-sized, pause-aware speech segments.

Two separate problems, one split:

1. The VITS voices were trained on short utterances (a few seconds of
   studio speech each); feeding them a huge block of text in one shot
   degrades quality and risks the duration predictor producing a
   pathologically long, memory-heavy output.

2. The Nepali text cleaners (models/nepali-vits-tts/nepali_cleaners.py)
   strip "।", "॥" and "," down to plain whitespace before the model ever
   sees them -- so today there is zero acoustic difference between a
   sentence break and an ordinary word gap; everything runs on.

So instead of feeding the model one long string, we split on every comma
and sentence-ender, synthesize each piece separately, and stitch the
pieces back together with an explicit silence gap sized by which
punctuation mark ended that piece. That gives real pauses and, as a
side effect, keeps every individual inference short and in-distribution.
"""
import re

CHUNK_CHARS = 400

# Pause length (seconds) to insert after a segment ending in each mark.
PAUSE_SECONDS = {
    ",": 1.0,
    "।": 1.0,
    "॥": 1.0,
    ".": 1.0,
    "!": 1.0,
    "?": 1.0,
}
DEFAULT_PAUSE = 0.15  # segment had no trailing punctuation (forced length split)

_BREAK_CHARS = "".join(PAUSE_SECONDS)
_SEGMENT_RE = re.compile(
    rf"([^{_BREAK_CHARS}\n]*[{_BREAK_CHARS}]+|[^{_BREAK_CHARS}\n]+$)", re.MULTILINE
)


def _pause_for(segment: str) -> float:
    stripped = segment.rstrip()
    if stripped and stripped[-1] in PAUSE_SECONDS:
        return PAUSE_SECONDS[stripped[-1]]
    return DEFAULT_PAUSE


def _split_oversized(segment: str, max_chars: int):
    """Safety net: break a very long punctuation-free run at word boundaries."""
    words = segment.split()
    pieces, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip() if current else word
        if len(candidate) <= max_chars or not current:
            current = candidate
        else:
            pieces.append(current)
            current = word
    if current:
        pieces.append(current)
    return pieces


def split_with_pauses(text: str, max_chars: int = CHUNK_CHARS):
    """Returns a list of (segment_text, pause_after_seconds) tuples."""
    raw_segments = [s.strip() for s in _SEGMENT_RE.findall(text)]
    raw_segments = [s for s in raw_segments if s]

    result = []
    for segment in raw_segments:
        pause = _pause_for(segment)
        if len(segment) <= max_chars:
            result.append((segment, pause))
            continue
        pieces = _split_oversized(segment, max_chars)
        for piece in pieces[:-1]:
            result.append((piece, DEFAULT_PAUSE))
        if pieces:
            result.append((pieces[-1], pause))

    return result

"""Normalizes punctuation commonly found in real-world scripts (ellipses,
smart quotes, em/en dashes) into forms the voice models were trained on,
so pasted content from docs/editors doesn't get rejected over cosmetic
punctuation differences.
"""
import re

_REPLACEMENTS = {
    "…": " ",  # … horizontal ellipsis -> space (treated like a pause)
    "—": " ",  # — em dash
    "–": " ",  # – en dash
    "‘": "'",  # ‘
    "’": "'",  # ’
    "“": '"',  # “
    "”": '"',  # ”
}

# Everything the strictest voice (voice_female's grapheme set) accepts:
# Devanagari block, the zero-width joiners it explicitly lists, and its
# punctuation set. Superset-safe for the other voices too -- nothing here
# strips characters they'd need but this one wouldn't accept.
_ALLOWED_RE = re.compile(r"[ऀ-ॿ‌‍ !(),.:;?।॥]")


def sanitize_text(text: str) -> str:
    for old, new in _REPLACEMENTS.items():
        text = text.replace(old, new)
    return text


def strip_unsupported(text: str) -> str:
    """Last-resort safety net: replace any character no voice can speak
    (a transliteration miss, an emoji, a stray symbol) with a space, so a
    handful of bad characters can never hard-fail a whole request again.
    """
    return "".join(c if (_ALLOWED_RE.match(c) or c.isspace()) else " " for c in text)

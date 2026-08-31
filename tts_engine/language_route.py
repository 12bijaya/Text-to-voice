"""Detects genuine English words embedded in otherwise-Nepali text (tech
terms, brand names, proper nouns -- "Technology", "Update", "WiFi") so they
can be routed to a real English voice instead of being forced through the
Nepali transliterator, which has no idea what English phonetics are and
just guesses a Devanagari spelling.

This is inherently fuzzy: casual romanized Nepali and English share the
Latin alphabet, and plenty of very common short Nepali words ("ho", "ma",
"cha", "yo", "man") happen to collide with real English words/abbreviations
of the same spelling. Getting this wrong either way has a real cost (an
English word mispronounced as Nepali, or worse, a common Nepali word like
"ho" mispronounced as English) -- so the bar is set conservatively: only
words that are both reasonably long AND unambiguously common in English
get classified as English. Short or borderline words fall back to the
Nepali pipeline, which is the safer failure mode.
"""
import re

from .transliterate import is_romanized

_WORD_SPLIT_RE = re.compile(r"(\s+)")
_STRIP_PUNCT_RE = re.compile(r"^[^\w]+|[^\w]+$")

MIN_LENGTH = 4
MIN_ZIPF = 4.0

_wordfreq = None


def _get_zipf_frequency():
    global _wordfreq
    if _wordfreq is None:
        from wordfreq import zipf_frequency

        _wordfreq = zipf_frequency
    return _wordfreq


def classify_word(word: str) -> str:
    """Returns 'en' or 'ne' for a single (already whitespace-trimmed) word."""
    core = _STRIP_PUNCT_RE.sub("", word)
    if not core or not is_romanized(core):
        return "ne"
    if len(core) < MIN_LENGTH:
        return "ne"
    zipf_frequency = _get_zipf_frequency()
    if zipf_frequency(core.lower(), "en") >= MIN_ZIPF:
        return "en"
    return "ne"


def split_by_language(text: str):
    """Returns a list of (run_text, lang) pairs, grouping consecutive
    same-language words together so a run of English words gets spoken as
    one fluent phrase rather than word-by-word.
    """
    parts = [p for p in _WORD_SPLIT_RE.split(text) if p]

    runs = []
    buf = ""
    buf_lang = None
    for part in parts:
        if part.isspace():
            buf += part
            continue
        lang = classify_word(part)
        if buf_lang is None or lang == buf_lang:
            buf += part
            buf_lang = lang
        else:
            runs.append((buf.strip(), buf_lang))
            buf = part
            buf_lang = lang

    if buf.strip():
        runs.append((buf.strip(), buf_lang))

    return runs

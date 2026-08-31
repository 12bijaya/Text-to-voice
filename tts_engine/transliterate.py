"""Romanized ("kasto chha") Nepali -> Devanagari, via nepali-unicode-converter
(the same phonetic-typing convention used by most Nepali Unicode typing
tools: doubled consonants mark aspirated/retroflex sounds, e.g. "chha"->छ
vs "cha"->च, and doubled or "aa"-suffixed vowels mark long vowels).

Runs per-word rather than on the whole string at once, so a mostly-Devanagari
sentence with a stray romanized word (or vice versa) still gets that one
word converted instead of silently skipping it.

nepali-unicode-converter's mapping table is lowercase-only (its capital
letters are reserved for a few specific retroflex-consonant patterns like
"Ta"/"Da"/"Na" -- there's no general uppercase convention). When a
capitalized word doesn't hit one of those exact patterns, the library's
character-by-character consumer has no fallback: it just passes the
unmatched character through completely untouched, leaving raw Latin
letters in what's supposed to be Devanagari output. That's what crashed
the voice models with "unsupported characters" errors on ordinary
capitalized words (sentence-initial capitals, acronyms, proper nouns) --
this wasn't a niche edge case, it was any capital letter outside that
narrow pattern set. Fixed here by retrying any word that still has Latin
letters after the first pass, lowercased.
"""
import re
import threading

_lock = threading.Lock()
_converter = None

_DEVANAGARI_RE = re.compile(r"[ऀ-ॿ]")
_LATIN_LETTER_RE = re.compile(r"[A-Za-z]")
_WORD_SPLIT_RE = re.compile(r"(\s+)")


def is_romanized(text: str) -> bool:
    """True if the text has no Devanagari characters at all."""
    return not _DEVANAGARI_RE.search(text)


def _get_converter():
    global _converter
    with _lock:
        if _converter is None:
            from nepali_unicode_converter.convert import Converter

            _converter = Converter()
        return _converter


def _convert_word(converter, word: str) -> str:
    result = converter.convert(word)
    if _LATIN_LETTER_RE.search(result) and word != word.lower():
        # Some fragment didn't match the (lowercase-only) mapping table --
        # retry lowercased rather than leave raw Latin letters in the output.
        retry = converter.convert(word.lower())
        if not _LATIN_LETTER_RE.search(retry):
            return retry
    return result


def to_devanagari(text: str) -> str:
    if not text:
        return text
    converter = _get_converter()
    parts = _WORD_SPLIT_RE.split(text)
    return "".join(
        _convert_word(converter, part) if part and is_romanized(part) else part
        for part in parts
    )

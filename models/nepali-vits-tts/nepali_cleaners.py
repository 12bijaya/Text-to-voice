import re
import unicodedata

_whitespace_re = re.compile(r'\s+')

_NEPALI_DIGIT_MAP = {
    '०': 'शून्य',
    '१': 'एक',
    '२': 'दुई',
    '३': 'तीन',
    '४': 'चार',
    '५': 'पाँच',
    '६': 'छ',
    '७': 'सात',
    '८': 'आठ',
    '९': 'नौ',
}

_STRIP_CHARS = set(['!', '?', ',', '।', '॥', '"', "'", '(', ')', '[', ']', '{', '}', '+', '-', '*', '/', '=', '<', '>', '@', '#', '$', '%', '^', '&', '_', '~', '`', '|', '\\'])


def collapse_whitespace(text):
    return re.sub(_whitespace_re, ' ', text)


def nepali_cleaners(text):
    text = unicodedata.normalize('NFC', text)
    text = ''.join(_NEPALI_DIGIT_MAP.get(c, c) for c in text)
    text = ''.join(' ' if c in _STRIP_CHARS else c for c in text)
    text = collapse_whitespace(text).strip()
    return text

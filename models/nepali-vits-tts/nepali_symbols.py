"""Nepali (Devanagari) symbol set for VITS."""

_pad = "_"
_punctuation = " !(),.:;?"
_letters = (
    "ँंः"
    "अआइईउऊऋएऐओऔ"
    "कखगघङचछजझञ"
    "टठडढणतथदधन"
    "पफबभमयरलव"
    "शषसह"
    "ािीुूृेैोौ्"
    "ॠ‌‍"
)

symbols = [_pad] + list(_punctuation) + list(_letters)

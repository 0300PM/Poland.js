from __future__ import annotations

import unicodedata

EXTRA_ID_START = "_$"
EXTRA_ID_CONTINUE = "_$\u200c\u200d"
COMBINING_CATEGORIES = frozenset({"Mn", "Mc", "Nd", "Pc"})
LETTER_CATEGORY = "Nl"


def is_identifier_start(char: str) -> bool:
    if char in EXTRA_ID_START:
        return True
    if char.isalpha():
        return True
    return unicodedata.category(char) == LETTER_CATEGORY


def is_identifier_part(char: str) -> bool:
    if is_identifier_start(char):
        return True
    if char.isdigit() or char in EXTRA_ID_CONTINUE:
        return True
    return unicodedata.category(char) in COMBINING_CATEGORIES

from __future__ import annotations

import unicodedata

EXTRA_ID_START = frozenset("_$")
EXTRA_ID_CONTINUE = frozenset("_$\u200c\u200d")
COMBINING_CATEGORIES = frozenset({"Mn", "Mc", "Nd", "Pc"})
LETTER_CATEGORY = "Nl"
ASCII_IDENTIFIER_START = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_$"
)
ASCII_IDENTIFIER_PART = ASCII_IDENTIFIER_START | frozenset("0123456789")


def is_identifier_start(char: str) -> bool:
    if char in EXTRA_ID_START:
        return True
    if char.isalpha():
        return True
    return unicodedata.category(char) == LETTER_CATEGORY


def is_identifier_part(char: str) -> bool:
    if char in ASCII_IDENTIFIER_PART:
        return True
    if char.isalpha():
        return True
    if char in EXTRA_ID_CONTINUE or char.isdigit():
        return True
    return unicodedata.category(char) in COMBINING_CATEGORIES

from __future__ import annotations

from poland_js.core.context import TokenContext
from poland_js.core.token import PUNCT
from poland_js.tables.globals import GLOBAL_ALIASES
from poland_js.tables.members import (
    BUILTIN_MEMBER_ALIASES,
    COLLECTION_MEMBER_ALIASES,
    COLLECTION_NATIVE_MEMBERS,
    COLLECTION_RECEIVERS,
    COMMON_MEMBER_ALIASES,
)

COMMON_NATIVE_NAMES = frozenset({"toLocaleString", "toISOString", "toJSON"})
OWN_MEMBER_ALIASES = {
    "wartość": "value",
}


def translate_member(context: TokenContext, index: int) -> str | None:
    word = context.tokens[index].text
    receiver = receiver_name(context, index)
    translated = _translate_builtin_member(receiver, word)
    if translated is not None:
        return translated
    if _is_collection_receiver(context, receiver):
        return _translate_collection_member(word)
    if not context.is_member_name(index):
        own = OWN_MEMBER_ALIASES.get(word)
        if own is not None:
            return own
    translated = COMMON_MEMBER_ALIASES.get(word)
    if translated is not None:
        return translated
    return word if word in COMMON_NATIVE_NAMES else None


def _translate_builtin_member(receiver: str, word: str) -> str | None:
    specific = _specific_aliases(receiver)
    if specific is None:
        return None
    return specific.get(word)


def _translate_collection_member(word: str) -> str | None:
    translated = COLLECTION_MEMBER_ALIASES.get(word)
    if translated is not None:
        return translated
    return word if word in COLLECTION_NATIVE_MEMBERS else None


def _specific_aliases(receiver: str) -> dict[str, str] | None:
    specific = BUILTIN_MEMBER_ALIASES.get(receiver)
    if specific is not None:
        return specific
    canonical = GLOBAL_ALIASES.get(receiver)
    if canonical is None:
        return None
    return BUILTIN_MEMBER_ALIASES.get(canonical)


def _is_collection_receiver(context: TokenContext, receiver: str) -> bool:
    if receiver in COLLECTION_RECEIVERS:
        return True
    return bool(receiver) and receiver in context.collection_names


def receiver_name(context: TokenContext, index: int) -> str:
    previous = context.previous_index(index)
    if previous < 0:
        return ""
    receiver = context.previous_index(previous)
    if receiver < 0:
        return ""
    token = context.tokens[receiver]
    if token.kind == PUNCT:
        return ""
    return token.text

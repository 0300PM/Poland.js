from __future__ import annotations

from poland_js.core.context import TokenContext
from poland_js.tables.members import BUILTIN_MEMBER_ALIASES, COMMON_MEMBER_ALIASES
from poland_js.tables.globals import GLOBAL_ALIASES

AMBIGUOUS_COLLECTION_ALIASES = {
    "dodaj": "add",
    "zawiera": "has",
    "usuńKlucz": "delete",
}


def translate_member(context: TokenContext, index: int) -> str | None:
    receiver = receiver_name(context, index)
    word = context.tokens[index].text
    specific = _specific_aliases(receiver)
    if specific is not None and word in specific:
        return specific[word]
    if _is_collection_receiver(context, receiver):
        if word in COLLECTION_MEMBER_ALIASES:
            return COLLECTION_MEMBER_ALIASES[word]
        return word if word in _COLLECTION_NATIVE_MEMBERS else None
    return COMMON_MEMBER_ALIASES.get(word)


def _specific_aliases(receiver: str) -> dict[str, str] | None:
    specific = BUILTIN_MEMBER_ALIASES.get(receiver)
    if specific is not None:
        return specific
    canonical = GLOBAL_ALIASES.get(receiver, receiver)
    return BUILTIN_MEMBER_ALIASES.get(canonical)


_COLLECTION_NATIVE_MEMBERS = frozenset(
    {
        "add",
        "has",
        "delete",
        "clear",
        "get",
        "set",
        "size",
        "keys",
        "values",
        "entries",
        "forEach",
    }
)

COLLECTION_MEMBER_ALIASES = {
    "dodaj": "add",
    "zawiera": "has",
    "usuńKlucz": "delete",
    "wyczyść": "clear",
    "pobierz": "get",
    "ustaw": "set",
    "rozmiar": "size",
    "klucze": "keys",
    "wartości": "values",
    "iteruj": "entries",
    "maKlucz": "has",
    "usuńOstatni": "delete",
}


def _is_collection_receiver(context: TokenContext, receiver: str) -> bool:
    if receiver in {"Map", "Set", "WeakMap", "WeakSet", "Zbiór", "SłabyZbiór", "SłabaMapa"}:
        return True
    return _declared_as_collection(context, receiver)


def _declared_as_collection(context: TokenContext, name: str) -> bool:
    tokens = context.tokens
    for index, token in enumerate(tokens):
        if token.text != name or context.is_direct_member(index):
            continue
        following = context.next_index(index)
        if following < 0 or tokens[following].text != "=":
            continue
        value_index = context.next_index(following)
        if value_index < 0:
            continue
        constructor_index = value_index
        if tokens[constructor_index].text in {"nowy", "new"}:
            constructor_index = context.next_index(constructor_index)
            if constructor_index < 0:
                continue
        if tokens[constructor_index].text in {
            "Mapa",
            "Map",
            "Zbiór",
            "Set",
            "SłabaMapa",
            "WeakMap",
            "SłabyZbiór",
            "WeakSet",
        }:
            return True
    return False


def receiver_name(context: TokenContext, index: int) -> str:
    previous_index = context.previous_index(index)
    if previous_index < 0:
        return ""
    receiver_index = context.previous_index(previous_index)
    if receiver_index < 0:
        return ""
    return context.tokens[receiver_index].text

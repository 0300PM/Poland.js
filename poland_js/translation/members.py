from __future__ import annotations

from poland_js.core.context import TokenContext
from poland_js.tables.members import BUILTIN_MEMBER_ALIASES, COMMON_MEMBER_ALIASES
from poland_js.tables.globals import GLOBAL_ALIASES


def translate_member(context: TokenContext, index: int) -> str | None:
    receiver = receiver_name(context, index)
    word = context.tokens[index].text
    specific = BUILTIN_MEMBER_ALIASES.get(receiver)
    if specific is not None and word in specific:
        return specific[word]
    canonical = GLOBAL_ALIASES.get(receiver, receiver)
    canonical_specific = BUILTIN_MEMBER_ALIASES.get(canonical)
    if canonical_specific is not None and word in canonical_specific:
        return canonical_specific[word]
    return COMMON_MEMBER_ALIASES.get(word)


def receiver_name(context: TokenContext, index: int) -> str:
    previous_index = context.previous_index(index)
    if previous_index < 0:
        return ""
    receiver_index = context.previous_index(previous_index)
    if receiver_index < 0:
        return ""
    return context.tokens[receiver_index].text

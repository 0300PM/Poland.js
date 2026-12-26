from __future__ import annotations

from poland_js.core.context import TokenContext
from poland_js.tables.globals import GLOBAL_ALIASES
from poland_js.tables.keywords import KEYWORDS
from poland_js.translation.contextual import translate_contextual
from poland_js.translation.members import translate_member


def translate_identifier(context: TokenContext, index: int) -> str | None:
    word = context.tokens[index].text
    if context.is_direct_member(index):
        return translate_member(context, index)
    if context.is_private_member(index):
        return None
    contextual = translate_contextual(context, index)
    if contextual is not None:
        return contextual
    if context.is_property_key(index) or context.is_member_name(index):
        return None
    if word in KEYWORDS:
        return KEYWORDS[word]
    if word in GLOBAL_ALIASES:
        return GLOBAL_ALIASES[word]
    return None

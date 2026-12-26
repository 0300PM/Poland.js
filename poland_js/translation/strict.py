from __future__ import annotations

from poland_js.core.context import TokenContext
from poland_js.core.token import IDENTIFIER
from poland_js.core.errors import PolandJSTranslationError
from poland_js.tables.keywords import (
    CONSTRUCTOR_ENGLISH,
    CONSTRUCTOR_POLISH,
    DEFAULT_ENGLISH,
    DEFAULT_POLISH,
    ENGLISH_KEYWORDS,
    MEMBER_CONTEXTUAL_ENGLISH,
    MODULE_CONTEXTUAL_ENGLISH,
)


def validate_strict(context: TokenContext) -> None:
    for index, token in enumerate(context.tokens):
        if token.kind != IDENTIFIER:
            continue
        if context.is_direct_member(index) or context.is_private_member(index):
            continue
        if context.is_property_key(index) and not context.enclosing_switch(index):
            continue
        if context.is_member_name(index) and not _is_constructor_declaration(context, index):
            continue
        _validate_word(context, index)


def _is_constructor_declaration(context: TokenContext, index: int) -> bool:
    token = context.tokens[index]
    return (
        token.text == CONSTRUCTOR_ENGLISH
        and context.enclosing_class(index)
        and context.is_member_position(index)
        and context.text(context.next_index(index)) == "("
    )


def _validate_word(context: TokenContext, index: int) -> None:
    token = context.tokens[index]
    word = token.text
    if word == DEFAULT_ENGLISH and context.enclosing_switch(index):
        _raise(context, token, DEFAULT_POLISH)
        return
    if word == CONSTRUCTOR_ENGLISH and context.enclosing_class(index):
        _raise(context, token, CONSTRUCTOR_POLISH)
        return
    if word in MODULE_CONTEXTUAL_ENGLISH and context.inside_module_declaration(index):
        _raise(context, token, MODULE_CONTEXTUAL_ENGLISH[word])
        return
    if word == "of" and context.inside_for_header(index):
        _raise(context, token, "z")
        return
    if word in MEMBER_CONTEXTUAL_ENGLISH and context.is_member_position(index):
        _raise(context, token, MEMBER_CONTEXTUAL_ENGLISH[word])
        return
    if word in ENGLISH_KEYWORDS:
        _raise(context, token, ENGLISH_KEYWORDS[word])


def _raise(context: TokenContext, token, polish: str) -> None:
    raise PolandJSTranslationError(
        f"angielskie słowo kluczowe {token.text!r} w wierszu {token.line}, kolumnie {token.column}; "
        f"użyj polskiego odpowiednika {polish!r}"
    )

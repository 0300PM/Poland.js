from __future__ import annotations

from poland_js.core.context import TokenContext
from poland_js.core.frames import FRAME_CLASS, FRAME_OBJECT
from poland_js.core.token import IDENTIFIER
from poland_js.tables.keywords import (
    DEFAULT_ENGLISH,
    MEMBER_CONTEXTUAL_ENGLISH,
    CONSTRUCTOR_ENGLISH,
)

CONTEXTUAL_TRANSLATORS = {
    "domyślnie": "_translate_default",
    "konstruktor": "_translate_constructor",
    "statyczna": "_translate_static",
    "z": "_translate_z",
    "w": "_translate_z",
    "asynchronicznie": "_translate_async",
}


def translate_contextual(context: TokenContext, index: int) -> str | None:
    word = context.tokens[index].text
    if word in {"pobierz", "ustaw"}:
        return _translate_accessor(context, index, word)
    if word == "w":
        if context.inside_for_header(index):
            return None
        return "in"
    translator_name = CONTEXTUAL_TRANSLATORS.get(word)
    if translator_name is None:
        return None
    return globals()[translator_name](context, index)


def _translate_default(context: TokenContext, index: int) -> str | None:
    previous_text = context.text(context.previous_index(index))
    next_text = context.text(context.next_index(index))
    if previous_text in {"eksportuj", "export"}:
        return "default"
    if context.enclosing_switch(index) and next_text == ":":
        return "default"
    return None


def _translate_constructor(context: TokenContext, index: int) -> str | None:
    if not context.enclosing_class(index):
        return None
    if not context.is_member_position(index):
        return None
    if context.text(context.next_index(index)) != "(":
        return None
    return "constructor"


def _translate_accessor(context: TokenContext, index: int, word: str) -> str | None:
    if context.frame_kind(index) not in {FRAME_CLASS, FRAME_OBJECT}:
        return None
    if not context.is_member_position(index):
        return None
    next_index = context.next_index(index)
    if next_index < 0 or context.tokens[next_index].text == "(":
        return None
    next_token = context.tokens[next_index]
    if next_token.kind in {IDENTIFIER, "literal"} or next_token.text in {"[", "#"}:
        return "get" if word == "pobierz" else "set"
    return None


def _translate_static(context: TokenContext, index: int) -> str | None:
    if not context.enclosing_class(index):
        return None
    if not context.is_member_position(index):
        return None
    next_text = context.text(context.next_index(index))
    if next_text in {"(", "=", ":", ";"}:
        return None
    return "static"


def _translate_async(context: TokenContext, index: int) -> str | None:
    if context.is_member_name(index):
        return None
    if context.frame_kind(index) in {FRAME_CLASS, FRAME_OBJECT} and context.is_member_position(index):
        next_index = context.next_index(index)
        if next_index >= 0 and context.tokens[next_index].kind == IDENTIFIER:
            after_name = context.next_index(next_index)
            if after_name >= 0 and context.text(after_name) in {"(", "=", ";"}:
                return "async"
    return "async"


def _translate_z(context: TokenContext, index: int) -> str | None:
    if context.inside_for_header(index):
        return "of"
    if context.inside_module_declaration(index):
        return "from"
    return None


def english_word_is_contextual(context: TokenContext, index: int) -> bool:
    word = context.tokens[index].text
    if word == DEFAULT_ENGLISH:
        return context.enclosing_switch(index) and context.text(context.next_index(index)) == ":"
    if word == CONSTRUCTOR_ENGLISH:
        return context.enclosing_class(index) and context.is_member_position(index)
    if word in MEMBER_CONTEXTUAL_ENGLISH:
        return context.is_member_position(index)
    return False

from __future__ import annotations

from poland_js.core.context import TokenContext
from poland_js.core.frames import FRAME_CLASS, FRAME_OBJECT
from poland_js.core.token import IDENTIFIER, LITERAL

MEMBER_FRAMES = frozenset({FRAME_CLASS, FRAME_OBJECT})
ACCESSOR_WORDS = {"pobierz": "get", "ustaw": "set"}
EXPORT_LEADS = frozenset({"eksportuj", "export"})
ACCESSOR_NAME_LEADS = frozenset({"[", "#"})
ASYNC_MEMBER_FOLLOWERS = frozenset({"(", "=", ";"})
STATIC_REJECTED_FOLLOWERS = frozenset({"(", "=", ":", ";"})


def translate_contextual(context: TokenContext, index: int) -> str | None:
    word = context.tokens[index].text
    accessor = ACCESSOR_WORDS.get(word)
    if accessor is not None:
        return _translate_accessor(context, index, accessor)
    if word == "w":
        return None if context.inside_for_header(index) else "in"
    translator = CONTEXTUAL_TRANSLATORS.get(word)
    if translator is None:
        return None
    return translator(context, index)


def _translate_default(context: TokenContext, index: int) -> str | None:
    previous_text = context.text(context.previous_index(index))
    if previous_text in EXPORT_LEADS:
        return "default"
    if context.enclosing_switch(index) and context.text(context.next_index(index)) == ":":
        return "default"
    return None


def _translate_constructor(context: TokenContext, index: int) -> str | None:
    if not context.enclosing_class(index) or not context.is_member_position(index):
        return None
    if context.text(context.next_index(index)) != "(":
        return None
    return "constructor"


def _translate_accessor(context: TokenContext, index: int, accessor: str) -> str | None:
    if context.frame_kind(index) not in MEMBER_FRAMES:
        return None
    if not context.is_member_position(index):
        return None
    next_index = context.next_index(index)
    if next_index < 0:
        return None
    next_token = context.tokens[next_index]
    if next_token.kind in {IDENTIFIER, LITERAL} or next_token.text in ACCESSOR_NAME_LEADS:
        return accessor
    return None


def _translate_static(context: TokenContext, index: int) -> str | None:
    if not context.enclosing_class(index) or not context.is_member_position(index):
        return None
    if context.text(context.next_index(index)) in STATIC_REJECTED_FOLLOWERS:
        return None
    return "static"


def _translate_async(context: TokenContext, index: int) -> str | None:
    if context.is_member_name(index):
        return None
    if context.frame_kind(index) in MEMBER_FRAMES and context.is_member_position(index):
        next_index = context.next_index(index)
        if next_index >= 0 and context.tokens[next_index].kind == IDENTIFIER:
            after_name = context.next_index(next_index)
            if after_name >= 0 and context.text(after_name) in ASYNC_MEMBER_FOLLOWERS:
                return "async"
    return "async"


def _translate_z(context: TokenContext, index: int) -> str | None:
    if context.inside_for_header(index):
        return "of"
    if context.inside_module_declaration(index):
        return "from"
    return None


CONTEXTUAL_TRANSLATORS = {
    "domyślnie": _translate_default,
    "konstruktor": _translate_constructor,
    "statyczna": _translate_static,
    "z": _translate_z,
    "asynchronicznie": _translate_async,
}

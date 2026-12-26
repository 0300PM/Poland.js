from __future__ import annotations

from poland_js.core.context import TokenContext
from poland_js.core.frames import build_frame_map
from poland_js.core.scanner import Scanner
from poland_js.core.token import IDENTIFIER
from poland_js.core.token_stream import TokenStream
from poland_js.translation.identifiers import translate_identifier
from poland_js.translation.strict import validate_strict


def transpile(source: str, *, strict_polish: bool = True) -> str:
    tokens = Scanner(source).scan()
    stream = TokenStream(tokens)
    frames = build_frame_map(tokens, stream)
    context = TokenContext(source, tokens, stream, frames)
    if strict_polish:
        validate_strict(context)
    return "".join(_render_token(context, index) for index in range(len(tokens)))


def _render_token(context: TokenContext, index: int) -> str:
    token = context.tokens[index]
    if token.kind != IDENTIFIER:
        return token.text
    translated = translate_identifier(context, index)
    return token.text if translated is None else translated

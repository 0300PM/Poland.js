from __future__ import annotations

import dataclasses


@dataclasses.dataclass(frozen=True, slots=True)
class Token:
    kind: str
    text: str
    start: int
    end: int
    line: int = 1
    column: int = 1
    depth: int = 0


WHITESPACE = "ws"
COMMENT = "comment"
IDENTIFIER = "identifier"
NUMBER = "number"
LITERAL = "literal"
REGEX = "regex"
PUNCT = "punct"
TEMPLATE_DELIM = "template_delim"
TEMPLATE_TEXT = "template_text"
TEMPLATE_EXPR_START = "template_expr_start"
TEMPLATE_EXPR_END = "template_expr_end"
PRIVATE_NAME = "private_name"

TRIVIA_KINDS = frozenset({WHITESPACE, COMMENT})

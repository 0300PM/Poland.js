from __future__ import annotations

from typing import Sequence

from poland_js.core.operators import CLOSE_TO_OPEN, OPEN_TO_CLOSE
from poland_js.core.token import PUNCT, Token


def match_delimiters(tokens: Sequence[Token], significant: Sequence[int]) -> dict[int, int]:
    pairs: dict[int, int] = {}
    stack: list[int] = []
    for index in significant:
        token = tokens[index]
        if token.kind != PUNCT:
            continue
        if token.text in OPEN_TO_CLOSE:
            stack.append(index)
            continue
        if token.text in CLOSE_TO_OPEN and stack:
            if tokens[stack[-1]].text == CLOSE_TO_OPEN[token.text]:
                opening = stack.pop()
                pairs[opening] = index
                pairs[index] = opening
    return pairs

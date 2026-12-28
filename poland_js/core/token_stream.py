from __future__ import annotations

from typing import Sequence

from poland_js.core.token import PUNCT, Token, TRIVIA_KINDS


class TokenStream:
    __slots__ = ("tokens", "size", "significant", "previous", "following", "positions", "trivia")

    def __init__(self, tokens: Sequence[Token]) -> None:
        self.tokens = list(tokens)
        self.size = len(self.tokens)
        self.significant: list[int] = []
        self.previous: list[int] = [-1] * self.size
        self.following: list[int] = [-1] * self.size
        self.positions: list[int] = [-1] * self.size
        self.trivia: list[bool] = [False] * self.size
        last = -1
        for index, token in enumerate(self.tokens):
            if token.kind in TRIVIA_KINDS:
                self.trivia[index] = True
            else:
                self.previous[index] = last
                self.positions[index] = len(self.significant)
                self.significant.append(index)
                last = index
        upcoming = -1
        for index in range(self.size - 1, -1, -1):
            if not self.trivia[index]:
                self.following[index] = upcoming
                upcoming = index

    def position_of(self, token_index: int) -> int:
        if token_index < 0 or token_index >= self.size:
            return -1
        return self.positions[token_index]

    def significant_at(self, position: int) -> int:
        if position < 0 or position >= len(self.significant):
            return -1
        return self.significant[position]

    def next_text(self, token_index: int) -> str:
        following = self.following[token_index]
        return self.tokens[following].text if following >= 0 else ""

    def previous_text(self, token_index: int) -> str:
        previous = self.previous[token_index]
        return self.tokens[previous].text if previous >= 0 else ""

    def is_punct(self, token_index: int, text: str) -> bool:
        token = self.tokens[token_index]
        return token.kind == PUNCT and token.text == text

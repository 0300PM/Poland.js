from __future__ import annotations

from typing import Sequence

from poland_js.core.token import Token, TRIVIA_KINDS


class TokenStream:
    def __init__(self, tokens: Sequence[Token]) -> None:
        self.tokens = list(tokens)
        self.size = len(self.tokens)
        self.significant = [
            index for index, token in enumerate(self.tokens) if token.kind not in TRIVIA_KINDS
        ]
        self._positions = {token_index: position for position, token_index in enumerate(self.significant)}
        self.previous = self._build_previous()
        self.following = self._build_following()

    def _build_previous(self) -> list[int]:
        result = [-1] * self.size
        last = -1
        for index in range(self.size):
            result[index] = last
            if self.tokens[index].kind not in TRIVIA_KINDS:
                last = index
        return result

    def _build_following(self) -> list[int]:
        result = [-1] * self.size
        upcoming = -1
        for index in range(self.size - 1, -1, -1):
            result[index] = upcoming
            if self.tokens[index].kind not in TRIVIA_KINDS:
                upcoming = index
        return result

    def position_of(self, token_index: int) -> int:
        return self._positions.get(token_index, -1)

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
        return token.kind == "punct" and token.text == text

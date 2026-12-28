from __future__ import annotations

import dataclasses
from typing import Sequence

from poland_js.core.delimiters import match_delimiters
from poland_js.core.operators import CLOSE_TO_OPEN
from poland_js.core.token import IDENTIFIER, PUNCT, Token
from poland_js.core.token_stream import TokenStream

FRAME_BLOCK = "block"
FRAME_OBJECT = "object"
FRAME_CLASS = "class"
FRAME_SWITCH = "switch"
FRAME_PAREN = "paren"
FRAME_BRACKET = "bracket"

BRACE_FRAMES = frozenset({FRAME_BLOCK, FRAME_OBJECT, FRAME_CLASS, FRAME_SWITCH})

OBJECT_OPEN_PREDECESSORS = frozenset(
    {
        "=",
        "(",
        "[",
        ",",
        ":",
        "?",
        "zwróć",
        "rzuć",
        "oddaj",
        "stała",
        "niech",
        "zmienna",
        "domyślnie",
        "czekaj",
        "default",
        "await",
        "yield",
        "return",
        "const",
        "let",
        "var",
        "new",
        "nowy",
        "=>",
        "&&",
        "||",
        "??",
        "+",
        "-",
        "*",
        "/",
        "%",
        "**",
        "!",
        "~",
        "typ",
        "typeof",
        "bezWartości",
        "void",
        "usuń",
        "delete",
        "jestInstancją",
        "instanceof",
        "w",
        "in",
        "oraz",
        "lub",
        "nie",
        "<",
        ">",
        "<=",
        ">=",
        "==",
        "===",
        "!=",
        "!==",
        "&",
        "|",
        "^",
        "<<",
        ">>",
        ">>>",
    }
)

CLASS_KEYWORDS = frozenset({"klasa", "class"})
FUNCTION_KEYWORDS = frozenset({"funkcja", "function"})
SWITCH_KEYWORDS = frozenset({"wybierz", "switch"})
CLASS_BODY_TERMINATORS = frozenset({";", "=>", "{", "}"})
CLOSING_DELIMITERS = frozenset({")", "]"})


@dataclasses.dataclass(frozen=True, slots=True)
class Frame:
    kind: str
    token_index: int


class FrameMap:
    __slots__ = ("tokens", "stream", "pairs", "frames_at", "enclosing_at")

    def __init__(self, tokens: Sequence[Token], stream: TokenStream, pairs: dict[int, int]) -> None:
        self.tokens = tokens
        self.stream = stream
        self.pairs = pairs
        size = len(tokens)
        self.frames_at: list[tuple[Frame, ...]] = [()] * size
        self.enclosing_at: list[Frame | None] = [None] * size
        self._build()

    def _build(self) -> None:
        stack: list[Frame] = []
        enclosing: Frame | None = None
        tokens = self.tokens
        for index, token in enumerate(tokens):
            if token.kind == PUNCT and token.text in CLOSE_TO_OPEN:
                opening = self.pairs.get(index)
                while stack and opening is not None and stack[-1].token_index >= opening:
                    stack.pop()
                enclosing = self._enclosing_brace_of(stack)
            self.frames_at[index] = tuple(stack)
            self.enclosing_at[index] = enclosing
            if token.kind != PUNCT:
                continue
            text = token.text
            if text == "{":
                kind = self._classify_brace(index, stack)
                frame = Frame(kind, index)
                stack.append(frame)
                enclosing = frame
            elif text == "(":
                stack.append(Frame(FRAME_PAREN, index))
            elif text == "[":
                stack.append(Frame(FRAME_BRACKET, index))
            elif text in CLOSE_TO_OPEN and self.pairs.get(index) is None:
                self._drop_unmatched_frame(stack)

    def _enclosing_brace_of(self, stack: Sequence[Frame]) -> Frame | None:
        for frame in reversed(stack):
            if frame.kind in BRACE_FRAMES:
                return frame
        return None

    def _drop_unmatched_frame(self, stack: list[Frame]) -> None:
        for position in range(len(stack) - 1, -1, -1):
            if stack[position].kind in BRACE_FRAMES:
                del stack[position:]
                return

    def _classify_brace(self, open_index: int, stack: Sequence[Frame]) -> str:
        previous_index = self.stream.previous[open_index]
        if previous_index < 0:
            return self._classify_by_prefix(open_index)
        previous_text = self.tokens[previous_index].text
        if previous_text == ")":
            return self._classify_after_paren(previous_index)
        if previous_text in OBJECT_OPEN_PREDECESSORS:
            if previous_text == ":" and stack and stack[-1].kind == FRAME_SWITCH:
                return FRAME_BLOCK
            return FRAME_OBJECT
        return self._classify_by_prefix(open_index)

    def _classify_by_prefix(self, open_index: int) -> str:
        if self._class_body_precedes(open_index):
            return FRAME_CLASS
        return FRAME_BLOCK

    def _classify_after_paren(self, paren_close_index: int) -> str:
        paren_open = self.pairs.get(paren_close_index)
        if paren_open is None:
            return FRAME_BLOCK
        owner_index = self.stream.previous[paren_open]
        if owner_index < 0:
            return FRAME_BLOCK
        if self.tokens[owner_index].text in SWITCH_KEYWORDS:
            return FRAME_SWITCH
        return FRAME_BLOCK

    def _class_body_precedes(self, open_index: int) -> bool:
        position = self.stream.position_of(open_index) - 1
        significant = self.stream.significant
        tokens = self.tokens
        while position >= 0:
            index = significant[position]
            token = tokens[index]
            text = token.text
            if token.kind == PUNCT and text in CLOSING_DELIMITERS:
                opening = self.pairs.get(index)
                if opening is not None and opening < index:
                    position = self.stream.position_of(opening) - 1
                    continue
            if text in CLASS_BODY_TERMINATORS:
                return False
            if token.kind == IDENTIFIER:
                if text in CLASS_KEYWORDS:
                    return True
                if text in FUNCTION_KEYWORDS:
                    return False
            position -= 1
        return False

    def frames(self, index: int) -> tuple[Frame, ...]:
        return self.frames_at[index]

    def top(self, index: int) -> Frame | None:
        frames = self.frames_at[index]
        return frames[-1] if frames else None

    def enclosing_brace(self, index: int) -> Frame | None:
        return self.enclosing_at[index]

    def brace_kinds(self, index: int) -> tuple[str, ...]:
        return tuple(
            frame.kind for frame in self.frames_at[index] if frame.kind in BRACE_FRAMES
        )


def build_frame_map(tokens: Sequence[Token], stream: TokenStream) -> FrameMap:
    pairs = match_delimiters(tokens, stream.significant)
    return FrameMap(tokens, stream, pairs)

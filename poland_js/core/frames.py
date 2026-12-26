from __future__ import annotations

import dataclasses
from typing import Sequence

from poland_js.core.delimiters import match_delimiters
from poland_js.core.operators import CLOSE_TO_OPEN
from poland_js.core.token import Token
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

CONTROL_PAREN_OWNERS = frozenset(
    {
        "jeśli",
        "jeżeli",
        "dla",
        "dopóki",
        "przechwyć",
        "if",
        "for",
        "while",
        "catch",
        "with",
        "wrazZ",
        "wybierz",
        "switch",
    }
)


@dataclasses.dataclass(frozen=True, slots=True)
class Frame:
    kind: str
    token_index: int


class FrameMap:
    def __init__(self, tokens: Sequence[Token], stream: TokenStream, pairs: dict[int, int]) -> None:
        self.tokens = tokens
        self.stream = stream
        self.pairs = pairs
        self.frames_at: list[tuple[Frame, ...]] = [()] * len(tokens)
        self._build()

    def _build(self) -> None:
        stack: list[Frame] = []
        for index, token in enumerate(self.tokens):
            self.frames_at[index] = tuple(stack)
            if token.kind != "punct":
                continue
            if token.text == "{":
                kind = self._classify_brace(index, stack)
                stack.append(Frame(kind, index))
            elif token.text == "(":
                stack.append(Frame(FRAME_PAREN, index))
            elif token.text == "[":
                stack.append(Frame(FRAME_BRACKET, index))
            elif token.text in CLOSE_TO_OPEN:
                self._pop_to_matching_brace(stack, index)

    def _pop_to_matching_brace(self, stack: list[Frame], close_index: int) -> None:
        opening = self.pairs.get(close_index)
        if opening is None:
            for position in range(len(stack) - 1, -1, -1):
                if stack[position].kind in BRACE_FRAMES:
                    del stack[position:]
                    return
            return
        for position in range(len(stack) - 1, -1, -1):
            if stack[position].token_index == opening:
                del stack[position:]
                return

    def _classify_brace(self, open_index: int, stack: Sequence[Frame]) -> str:
        previous_index = self.stream.previous[open_index]
        previous_text = self.tokens[previous_index].text if previous_index >= 0 else ""
        if previous_index >= 0 and previous_text == ")":
            return self._classify_after_paren(previous_index)
        if previous_text in OBJECT_OPEN_PREDECESSORS:
            if previous_text == ":" and stack and stack[-1].kind == FRAME_SWITCH:
                return FRAME_BLOCK
            return FRAME_OBJECT
        if self._class_body_precedes(open_index):
            return FRAME_CLASS
        return FRAME_BLOCK

    def _classify_after_paren(self, paren_close_index: int) -> str:
        paren_open = self.pairs.get(paren_close_index)
        owner_index = self.stream.previous[paren_open] if paren_open is not None else -1
        if owner_index < 0:
            return FRAME_BLOCK
        owner_text = self.tokens[owner_index].text
        if owner_text in {"wybierz", "switch"}:
            return FRAME_SWITCH
        if owner_text in CONTROL_PAREN_OWNERS:
            return FRAME_BLOCK
        return FRAME_BLOCK

    def _class_body_precedes(self, open_index: int) -> bool:
        position = self.stream.position_of(open_index) - 1
        significant = self.stream.significant
        while position >= 0:
            index = significant[position]
            token = self.tokens[index]
            if token.kind == "punct" and token.text in {")", "]"}:
                opening = self.pairs.get(index)
                if opening is not None and opening < index:
                    position = self.stream.position_of(opening) - 1
                    continue
            if token.text in {";", "=>"}:
                return False
            if token.kind == "punct" and token.text in {"{", "}"}:
                return False
            if token.kind == "identifier" and token.text in {"funkcja", "function"}:
                return False
            if token.kind == "identifier" and token.text in {"klasa", "class"}:
                return True
            position -= 1
        return False

    def frames(self, index: int) -> tuple[Frame, ...]:
        return self.frames_at[index]

    def top(self, index: int) -> Frame | None:
        frames = self.frames_at[index]
        return frames[-1] if frames else None

    def enclosing_brace(self, index: int) -> Frame | None:
        for frame in reversed(self.frames_at[index]):
            if frame.kind in BRACE_FRAMES:
                return frame
        return None

    def brace_kinds(self, index: int) -> tuple[str, ...]:
        return tuple(
            frame.kind for frame in self.frames_at[index] if frame.kind in BRACE_FRAMES
        )


def build_frame_map(tokens: Sequence[Token], stream: TokenStream) -> FrameMap:
    pairs = match_delimiters(tokens, stream.significant)
    return FrameMap(tokens, stream, pairs)

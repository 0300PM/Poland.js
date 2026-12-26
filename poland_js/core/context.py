from __future__ import annotations

from typing import Sequence

from poland_js.core.frames import Frame, FrameMap, FRAME_CLASS, FRAME_OBJECT, FRAME_SWITCH
from poland_js.core.token import Token
from poland_js.core.token_stream import TokenStream

MEMBER_LEAD_AFTER_NEWLINE_FRAMES = frozenset({FRAME_CLASS, FRAME_OBJECT})
MEMBER_PRECEDING_PUNCTUATION = frozenset({"{", ",", ";", "}"})
MEMBER_PRECEDING_KEYWORDS = frozenset(
    {"statyczna", "asynchronicznie", "pobierz", "ustaw", "static", "async", "get", "set"}
)
MEMBER_NAME_FOLLOWERS = frozenset({"(", ":", "=", ";"})
CLASS_MEMBER_NAME_FOLLOWERS = frozenset({"(", ":", "=", ";", "[", "#"})

FOR_LOOP_OWNERS = frozenset({"dla", "for"})
MODULE_OWNERS = frozenset({"importuj", "eksportuj", "import", "export"})
MODULE_TERMINATORS = frozenset(
    {
        "niech",
        "stała",
        "zmienna",
        "funkcja",
        "klasa",
        "jeśli",
        "jeżeli",
        "dla",
        "dopóki",
        "wybierz",
        "spróbuj",
        "rzuć",
        "zwróć",
        "eksportuj",
        "importuj",
        "przerwij",
        "kontynuuj",
        "wykonaj",
        "inaczej",
        "domyślnie",
        "let",
        "const",
        "var",
        "function",
        "class",
        "if",
        "for",
        "while",
        "switch",
        "try",
        "throw",
        "return",
        "export",
        "import",
        "break",
        "continue",
        "do",
        "else",
        "default",
    }
)


class TokenContext:
    def __init__(
        self,
        source: str,
        tokens: Sequence[Token],
        stream: TokenStream,
        frames: FrameMap,
    ) -> None:
        self.source = source
        self.tokens = tokens
        self.stream = stream
        self.frames = frames

    def text(self, index: int) -> str:
        return self.tokens[index].text if index >= 0 else ""

    def previous_index(self, index: int) -> int:
        return self.stream.previous[index]

    def next_index(self, index: int) -> int:
        return self.stream.following[index]

    def has_newline_between(self, left: int, right: int) -> bool:
        if left < 0 or right < 0:
            return False
        between = self.source[self.tokens[left].end : self.tokens[right].start]
        return "\n" in between or "\r" in between

    def is_member_position(self, index: int) -> bool:
        previous_index = self.previous_index(index)
        previous_text = self.text(previous_index)
        if previous_index < 0:
            return False
        if previous_text in MEMBER_PRECEDING_KEYWORDS:
            return True
        enclosing = self.frames.enclosing_brace(index)
        if enclosing is None:
            return False
        if enclosing.kind not in MEMBER_LEAD_AFTER_NEWLINE_FRAMES:
            return False
        if previous_text == "{":
            return True
        if previous_text in MEMBER_PRECEDING_PUNCTUATION:
            return True
        return self.has_newline_between(previous_index, index)

    def is_member_name(self, index: int) -> bool:
        if not self.is_member_position(index):
            return False
        next_index = self.next_index(index)
        next_text = self.text(next_index)
        enclosing = self.frames.enclosing_brace(index)
        if enclosing is None:
            return False
        if next_text in MEMBER_NAME_FOLLOWERS:
            return True
        return enclosing.kind == FRAME_CLASS and next_text in CLASS_MEMBER_NAME_FOLLOWERS

    def is_property_key(self, index: int) -> bool:
        next_index = self.next_index(index)
        return next_index >= 0 and self.tokens[next_index].kind == "punct" and self.text(next_index) == ":"

    def is_direct_member(self, index: int) -> bool:
        previous_index = self.previous_index(index)
        if previous_index < 0:
            return False
        token = self.tokens[previous_index]
        return token.kind == "punct" and token.text in {".", "?."}

    def is_private_member(self, index: int) -> bool:
        previous_index = self.previous_index(index)
        return previous_index >= 0 and self.text(previous_index) == "#"

    def inside_for_header(self, index: int) -> bool:
        position = self.stream.position_of(index) - 1
        significant = self.stream.significant
        while position >= 0:
            token_index = significant[position]
            token = self.tokens[token_index]
            if token.kind == "punct" and token.text == ")":
                opening = self.frames.pairs.get(token_index)
                if opening is not None:
                    position = self.stream.position_of(opening) - 1
                    continue
            if token.kind == "punct" and token.text == "(":
                owner_index = self.previous_index(token_index)
                return owner_index >= 0 and self.text(owner_index) in FOR_LOOP_OWNERS
            if token.text in {";", "{"}:
                return False
            position -= 1
        return False

    def inside_module_declaration(self, index: int) -> bool:
        position = self.stream.position_of(index) - 1
        significant = self.stream.significant
        while position >= 0:
            token = self.tokens[significant[position]]
            if token.text == ";":
                return False
            if token.kind == "identifier" and token.text in MODULE_OWNERS:
                return True
            if token.kind == "identifier" and token.text in MODULE_TERMINATORS:
                return False
            if token.text == "=>":
                return False
            position -= 1
        return False

    def enclosing_switch(self, index: int) -> bool:
        frame = self.frames.enclosing_brace(index)
        return frame is not None and frame.kind == FRAME_SWITCH

    def enclosing_class(self, index: int) -> bool:
        frame = self.frames.enclosing_brace(index)
        return frame is not None and frame.kind == FRAME_CLASS

    def enclosing_object(self, index: int) -> bool:
        frame = self.frames.enclosing_brace(index)
        return frame is not None and frame.kind == FRAME_OBJECT

    def frame_kind(self, index: int) -> str:
        frame = self.frames.enclosing_brace(index)
        return frame.kind if frame is not None else ""

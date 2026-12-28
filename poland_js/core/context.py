from __future__ import annotations

from typing import Sequence

from poland_js.core.frames import Frame, FrameMap, FRAME_CLASS, FRAME_OBJECT, FRAME_SWITCH
from poland_js.core.token import IDENTIFIER, PUNCT, Token
from poland_js.tables.members import COLLECTION_CONSTRUCTOR_LEADS, COLLECTION_CONSTRUCTORS
from poland_js.core.token_stream import TokenStream

MEMBER_LEAD_AFTER_NEWLINE_FRAMES = frozenset({FRAME_CLASS, FRAME_OBJECT})
MEMBER_PRECEDING_PUNCTUATION = frozenset({"{", ",", ";", "}"})
MEMBER_PRECEDING_KEYWORDS = frozenset(
    {"statyczna", "asynchronicznie", "pobierz", "ustaw", "static", "async", "get", "set"}
)
MEMBER_NAME_FOLLOWERS = frozenset({"(", ":", "=", ";"})
CLASS_MEMBER_NAME_FOLLOWERS = frozenset({"(", ":", "=", ";", "[", "#"})
DIRECT_MEMBER_LEADS = frozenset({".", "?."})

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
MODULE_STOP_PUNCTUATION = frozenset({";", "=>"})
FOR_HEADER_STOP_PUNCTUATION = frozenset({";", "{"})


def find_collection_names(tokens: Sequence[Token], stream: TokenStream) -> frozenset[str]:
    names: set[str] = set()
    significant = stream.significant
    following = stream.following
    for position, index in enumerate(significant):
        token = tokens[index]
        if token.kind != IDENTIFIER:
            continue
        equals = following[index]
        if equals < 0 or tokens[equals].text != "=":
            continue
        value = following[equals]
        if value < 0:
            continue
        if tokens[value].text in COLLECTION_CONSTRUCTOR_LEADS:
            value = following[value]
            if value < 0:
                continue
        if tokens[value].text in COLLECTION_CONSTRUCTORS:
            names.add(token.text)
    return frozenset(names)


class TokenContext:
    __slots__ = ("source", "tokens", "stream", "frames", "collection_names")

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
        self.collection_names = find_collection_names(tokens, stream)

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
        if previous_index < 0:
            return False
        previous_text = self.tokens[previous_index].text
        if previous_text in MEMBER_PRECEDING_KEYWORDS:
            return True
        enclosing = self.frames.enclosing_brace(index)
        if enclosing is None or enclosing.kind not in MEMBER_LEAD_AFTER_NEWLINE_FRAMES:
            return False
        if previous_text in MEMBER_PRECEDING_PUNCTUATION:
            return True
        return self.has_newline_between(previous_index, index)

    def is_member_name(self, index: int) -> bool:
        enclosing = self.frames.enclosing_brace(index)
        if enclosing is None:
            return False
        next_text = self.text(self.next_index(index))
        if next_text in MEMBER_NAME_FOLLOWERS:
            return self.is_member_position(index)
        return (
            enclosing.kind == FRAME_CLASS
            and next_text in CLASS_MEMBER_NAME_FOLLOWERS
            and self.is_member_position(index)
        )

    def is_property_key(self, index: int) -> bool:
        next_index = self.next_index(index)
        if next_index < 0:
            return False
        token = self.tokens[next_index]
        return token.kind == PUNCT and token.text == ":"

    def is_direct_member(self, index: int) -> bool:
        previous_index = self.previous_index(index)
        if previous_index < 0:
            return False
        token = self.tokens[previous_index]
        return token.kind == PUNCT and token.text in DIRECT_MEMBER_LEADS

    def is_private_member(self, index: int) -> bool:
        previous_index = self.previous_index(index)
        return previous_index >= 0 and self.tokens[previous_index].text == "#"

    def inside_for_header(self, index: int) -> bool:
        position = self.stream.positions[index] - 1
        significant = self.stream.significant
        tokens = self.tokens
        while position >= 0:
            token_index = significant[position]
            token = tokens[token_index]
            text = token.text
            if token.kind == PUNCT:
                if text == ")":
                    opening = self.frames.pairs.get(token_index)
                    if opening is not None:
                        position = self.stream.positions[opening] - 1
                        continue
                elif text == "(":
                    owner_index = self.previous_index(token_index)
                    return owner_index >= 0 and tokens[owner_index].text in FOR_LOOP_OWNERS
                elif text in FOR_HEADER_STOP_PUNCTUATION:
                    return False
            elif text in FOR_HEADER_STOP_PUNCTUATION:
                return False
            position -= 1
        return False

    def inside_module_declaration(self, index: int) -> bool:
        position = self.stream.positions[index] - 1
        significant = self.stream.significant
        tokens = self.tokens
        while position >= 0:
            token = tokens[significant[position]]
            text = token.text
            if token.kind == IDENTIFIER:
                if text in MODULE_OWNERS:
                    return True
                if text in MODULE_TERMINATORS:
                    return False
            elif text in MODULE_STOP_PUNCTUATION:
                return False
            position -= 1
        return False

    def enclosing_switch(self, index: int) -> bool:
        return self.frame_kind(index) == FRAME_SWITCH

    def enclosing_class(self, index: int) -> bool:
        return self.frame_kind(index) == FRAME_CLASS

    def enclosing_object(self, index: int) -> bool:
        return self.frame_kind(index) == FRAME_OBJECT

    def frame_kind(self, index: int) -> str:
        frame: Frame | None = self.frames.enclosing_at[index]
        return frame.kind if frame is not None else ""

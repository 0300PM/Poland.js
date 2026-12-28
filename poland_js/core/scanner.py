from __future__ import annotations

from poland_js.core.identifiers import ASCII_IDENTIFIER_PART, is_identifier_part, is_identifier_start
from poland_js.core.operators import (
    OPERATORS_BY_LENGTH,
    REGEX_FORBIDDEN_PREDECESSOR_KINDS,
    REGEX_PRECEDING_KEYWORDS,
    REGEX_PRECEDING_PAREN_OWNERS,
    REGEX_PRECEDING_PUNCTUATION,
)
from poland_js.core.token import (
    COMMENT,
    IDENTIFIER,
    LITERAL,
    NUMBER,
    PUNCT,
    REGEX,
    TEMPLATE_DELIM,
    TEMPLATE_EXPR_END,
    TEMPLATE_EXPR_START,
    TEMPLATE_TEXT,
    WHITESPACE,
    Token,
)

QUOTE_CHARS = frozenset("'\"")
LINE_BREAKS = frozenset("\r\n")
NUMBER_CHARS = frozenset("0123456789._")
EXPONENT_SIGNS = frozenset("+-")
EXPONENT_MARKERS = frozenset("eE")


class Scanner:
    __slots__ = (
        "source",
        "length",
        "tokens",
        "significant",
        "paren_stack",
        "last_closed_owner",
        "_line",
        "_line_start",
    )

    def __init__(self, source: str) -> None:
        self.source = source
        self.length = len(source)
        self.tokens: list[Token] = []
        self.significant: list[Token] = []
        self.paren_stack: list[str] = []
        self.last_closed_owner = ""
        self._line = 1
        self._line_start = 0

    def scan(self) -> list[Token]:
        self._scan_code(0, stop_at_template_brace=False, depth=0)
        return self.tokens

    def _emit(self, kind: str, start: int, end: int, depth: int) -> None:
        self.tokens.append(
            Token(
                kind=kind,
                text=self.source[start:end],
                start=start,
                end=end,
                line=self._line,
                column=start - self._line_start + 1,
                depth=depth,
            )
        )
        if kind == COMMENT or kind == WHITESPACE:
            self._advance_position(start, end)
            return
        self.significant.append(self.tokens[-1])
        self._track_delimiters(kind, start, end)
        self._advance_position(start, end)

    def _track_delimiters(self, kind: str, start: int, end: int) -> None:
        if kind == PUNCT:
            text = self.source[start:end]
            if text == "(":
                self.paren_stack.append(self._paren_owner())
                self.last_closed_owner = ""
            elif text == ")":
                if self.paren_stack:
                    self.last_closed_owner = self.paren_stack.pop()
            return
        if kind == TEMPLATE_EXPR_START:
            self.paren_stack.append("")
        elif kind == TEMPLATE_EXPR_END:
            if self.paren_stack:
                self.paren_stack.pop()

    def _paren_owner(self) -> str:
        significant = self.significant
        if len(significant) < 2:
            return ""
        return significant[-2].text

    def _advance_position(self, start: int, end: int) -> None:
        chunk = self.source[start:end]
        newlines = chunk.count("\n")
        if newlines:
            self._line += newlines
            self._line_start = start + chunk.rfind("\n") + 1

    def _scan_quoted(self, index: int, depth: int) -> int:
        quote = self.source[index]
        start = index
        index += 1
        while index < self.length:
            char = self.source[index]
            if char == "\\":
                index += 2
                continue
            index += 1
            if char == quote:
                break
        index = min(index, self.length)
        self._emit(LITERAL, start, index, depth)
        return index

    def _scan_line_comment(self, index: int, depth: int) -> int:
        start = index
        index = self._find_line_end(index + 2)
        self._emit(COMMENT, start, index, depth)
        return index

    def _find_line_end(self, index: int) -> int:
        source = self.source
        while index < self.length and source[index] not in LINE_BREAKS:
            index += 1
        return index

    def _scan_block_comment(self, index: int, depth: int) -> int:
        start = index
        end = self.source.find("*/", index + 2)
        index = self.length if end < 0 else end + 2
        self._emit(COMMENT, start, index, depth)
        return index

    def _scan_regex(self, index: int, depth: int) -> int | None:
        source = self.source
        start = index
        index += 1
        in_class = False
        escaped = False
        while index < self.length:
            char = source[index]
            if char in LINE_BREAKS:
                return None
            if escaped:
                escaped = False
                index += 1
                continue
            if char == "\\":
                escaped = True
                index += 1
                continue
            if char == "[":
                in_class = True
            elif char == "]":
                in_class = False
            elif char == "/" and not in_class:
                index += 1
                while index < self.length and self._is_regex_flag(source[index]):
                    index += 1
                self._emit(REGEX, start, index, depth)
                return index
            index += 1
        return None

    def _is_regex_flag(self, char: str) -> bool:
        return char in ASCII_IDENTIFIER_PART or (char >= "\x80" and is_identifier_part(char))

    def _can_start_regex(self) -> bool:
        significant = self.significant
        if not significant:
            return True
        previous = significant[-1]
        kind = previous.kind
        if kind == TEMPLATE_EXPR_START:
            return True
        if kind in REGEX_FORBIDDEN_PREDECESSOR_KINDS:
            return False
        text = previous.text
        if text == ")":
            return self._paren_owner_allows_regex()
        if kind == IDENTIFIER:
            return text in REGEX_PRECEDING_KEYWORDS
        return text in REGEX_PRECEDING_PUNCTUATION

    def _paren_owner_allows_regex(self) -> bool:
        return self.last_closed_owner in REGEX_PRECEDING_PAREN_OWNERS

    def _scan_template(self, index: int, depth: int) -> int:
        source = self.source
        self._emit(TEMPLATE_DELIM, index, index + 1, depth)
        index += 1
        chunk_start = index
        while index < self.length:
            char = source[index]
            if char == "\\":
                index += 2
                continue
            if char == "`":
                if chunk_start < index:
                    self._emit(TEMPLATE_TEXT, chunk_start, index, depth)
                self._emit(TEMPLATE_DELIM, index, index + 1, depth)
                return index + 1
            if char == "$" and index + 1 < self.length and source[index + 1] == "{":
                if chunk_start < index:
                    self._emit(TEMPLATE_TEXT, chunk_start, index, depth)
                self._emit(TEMPLATE_EXPR_START, index, index + 2, depth)
                index = self._scan_code(index + 2, stop_at_template_brace=True, depth=depth + 1)
                if index < self.length and source[index] == "}":
                    self._emit(TEMPLATE_EXPR_END, index, index + 1, depth)
                    index += 1
                chunk_start = index
                continue
            index += 1
        if chunk_start < self.length:
            self._emit(TEMPLATE_TEXT, chunk_start, self.length, depth)
        return self.length

    def _scan_number(self, index: int, depth: int) -> int:
        source = self.source
        start = index
        index += 1
        while index < self.length:
            char = source[index]
            if char in NUMBER_CHARS or ("a" <= char <= "z") or ("A" <= char <= "Z"):
                index += 1
                continue
            if char in EXPONENT_SIGNS and source[index - 1] in EXPONENT_MARKERS:
                index += 1
                continue
            break
        self._emit(NUMBER, start, index, depth)
        return index

    def _scan_identifier(self, index: int, depth: int) -> int:
        source = self.source
        start = index
        index += 1
        while index < self.length:
            char = source[index]
            if char in ASCII_IDENTIFIER_PART or (char >= "\x80" and is_identifier_part(char)):
                index += 1
                continue
            break
        self._emit(IDENTIFIER, start, index, depth)
        return index

    def _scan_operator(self, index: int, depth: int) -> int:
        source = self.source
        for length, group in zip((4, 3, 2), OPERATORS_BY_LENGTH):
            if index + length > self.length:
                continue
            candidate = source[index : index + length]
            if candidate not in group:
                continue
            if candidate == "?." and index + 2 < self.length and source[index + 2].isdigit():
                continue
            self._emit(PUNCT, index, index + length, depth)
            return index + length
        self._emit(PUNCT, index, index + 1, depth)
        return index + 1

    def _scan_whitespace(self, index: int, depth: int) -> int:
        source = self.source
        start = index
        index += 1
        while index < self.length and source[index].isspace():
            index += 1
        self._emit(WHITESPACE, start, index, depth)
        return index

    def _scan_code(self, index: int, *, stop_at_template_brace: bool, depth: int) -> int:
        source = self.source
        curly_depth = 0
        while index < self.length:
            char = source[index]
            if stop_at_template_brace and char == "}" and curly_depth == 0:
                return index
            step_start = index
            index = self._scan_step(index, depth)
            if char == "{":
                curly_depth += 1
            elif char == "}" and curly_depth:
                curly_depth -= 1
            if index <= step_start:
                index = step_start + 1
        return index

    def _scan_step(self, index: int, depth: int) -> int:
        source = self.source
        char = source[index]
        if char.isspace():
            return self._scan_whitespace(index, depth)
        if char == "/":
            following = source[index + 1] if index + 1 < self.length else ""
            if following == "/":
                return self._scan_line_comment(index, depth)
            if following == "*":
                return self._scan_block_comment(index, depth)
            if following and self._can_start_regex():
                regex_end = self._scan_regex(index, depth)
                if regex_end is not None:
                    return regex_end
            return self._scan_operator(index, depth)
        if char in QUOTE_CHARS:
            return self._scan_quoted(index, depth)
        if char == "`":
            return self._scan_template(index, depth)
        if char in ASCII_IDENTIFIER_PART or (char >= "\x80" and is_identifier_start(char)):
            return self._scan_identifier(index, depth)
        if char.isdigit() or (
            char == "." and index + 1 < self.length and source[index + 1].isdigit()
        ):
            return self._scan_number(index, depth)
        return self._scan_operator(index, depth)

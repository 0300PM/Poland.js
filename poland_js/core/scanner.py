from __future__ import annotations

from poland_js.core.identifiers import is_identifier_part, is_identifier_start
from poland_js.core.operators import (
    MULTI_CHAR_OPERATORS,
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
    TRIVIA_KINDS,
    WHITESPACE,
    Token,
)


class Scanner:
    def __init__(self, source: str) -> None:
        self.source = source
        self.length = len(source)
        self.tokens: list[Token] = []
        self._line = 1
        self._line_start = 0

    def scan(self) -> list[Token]:
        self._scan_code(0, stop_at_template_brace=False, depth=0)
        return self.tokens

    def _position(self, index: int) -> tuple[int, int]:
        return self._line, index - self._line_start + 1

    def _advance_position(self, start: int, end: int) -> None:
        chunk = self.source[start:end]
        newlines = chunk.count("\n")
        if newlines:
            self._line += newlines
            self._line_start = start + chunk.rfind("\n") + 1

    def _emit(self, kind: str, start: int, end: int, depth: int) -> None:
        line, column = self._position(start)
        self.tokens.append(
            Token(
                kind=kind,
                text=self.source[start:end],
                start=start,
                end=end,
                line=line,
                column=column,
                depth=depth,
            )
        )
        self._advance_position(start, end)

    def _scan_quoted(self, index: int, depth: int) -> int:
        quote = self.source[index]
        start = index
        index += 1
        while index < self.length:
            char = self.source[index]
            if char == "\\":
                index = min(self.length, index + 2)
                continue
            index += 1
            if char == quote:
                break
        self._emit(LITERAL, start, index, depth)
        return index

    def _scan_line_comment(self, index: int, depth: int) -> int:
        start = index
        index += 2
        while index < self.length and self.source[index] not in "\r\n":
            index += 1
        self._emit(COMMENT, start, index, depth)
        return index

    def _scan_block_comment(self, index: int, depth: int) -> int:
        start = index
        end = self.source.find("*/", index + 2)
        index = self.length if end < 0 else end + 2
        self._emit(COMMENT, start, index, depth)
        return index

    def _scan_regex(self, index: int, depth: int) -> int | None:
        start = index
        index += 1
        in_class = False
        escaped = False
        while index < self.length:
            char = self.source[index]
            if char in "\r\n":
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
                while index < self.length and is_identifier_part(self.source[index]):
                    index += 1
                self._emit(REGEX, start, index, depth)
                return index
            index += 1
        return None

    def _can_start_regex(self) -> bool:
        previous = next(
            (token for token in reversed(self.tokens) if token.kind not in TRIVIA_KINDS),
            None,
        )
        if previous is None or previous.kind == TEMPLATE_EXPR_START:
            return True
        if previous.kind in REGEX_FORBIDDEN_PREDECESSOR_KINDS:
            return False
        if previous.kind == IDENTIFIER and previous.text in REGEX_PRECEDING_KEYWORDS:
            return True
        if previous.text == ")":
            return self._paren_owner_allows_regex()
        return previous.text in REGEX_PRECEDING_PUNCTUATION

    def _paren_owner_allows_regex(self) -> bool:
        depth = 0
        significant = [token for token in self.tokens if token.kind not in TRIVIA_KINDS]
        for position in range(len(significant) - 1, -1, -1):
            token = significant[position]
            if token.text == ")":
                depth += 1
            elif token.text == "(":
                depth -= 1
                if depth == 0:
                    owner = significant[position - 1].text if position else ""
                    return owner in REGEX_PRECEDING_PAREN_OWNERS
        return False

    def _scan_template(self, index: int, depth: int) -> int:
        self._emit(TEMPLATE_DELIM, index, index + 1, depth)
        index += 1
        chunk_start = index
        while index < self.length:
            char = self.source[index]
            if char == "\\":
                index = min(self.length, index + 2)
                continue
            if char == "`":
                if chunk_start < index:
                    self._emit(TEMPLATE_TEXT, chunk_start, index, depth)
                self._emit(TEMPLATE_DELIM, index, index + 1, depth)
                return index + 1
            if char == "$" and index + 1 < self.length and self.source[index + 1] == "{":
                if chunk_start < index:
                    self._emit(TEMPLATE_TEXT, chunk_start, index, depth)
                self._emit(TEMPLATE_EXPR_START, index, index + 2, depth)
                index = self._scan_code(index + 2, stop_at_template_brace=True, depth=depth + 1)
                if index < self.length and self.source[index] == "}":
                    self._emit(TEMPLATE_EXPR_END, index, index + 1, depth)
                    index += 1
                chunk_start = index
                continue
            index += 1
        if chunk_start < self.length:
            self._emit(TEMPLATE_TEXT, chunk_start, self.length, depth)
        return self.length

    def _scan_number(self, index: int, depth: int) -> int:
        start = index
        index += 1
        while index < self.length:
            char = self.source[index]
            if char.isalnum() or char in "._":
                index += 1
                continue
            if char in "+-" and self.source[index - 1] in "eE":
                index += 1
                continue
            break
        self._emit(NUMBER, start, index, depth)
        return index

    def _scan_identifier(self, index: int, depth: int) -> int:
        start = index
        index += 1
        while index < self.length and is_identifier_part(self.source[index]):
            index += 1
        self._emit(IDENTIFIER, start, index, depth)
        return index

    def _scan_operator(self, index: int, depth: int) -> int:
        for operator in MULTI_CHAR_OPERATORS:
            if not self.source.startswith(operator, index):
                continue
            if operator == "?." and index + 2 < self.length and self.source[index + 2].isdigit():
                break
            self._emit(PUNCT, index, index + len(operator), depth)
            return index + len(operator)
        self._emit(PUNCT, index, index + 1, depth)
        return index + 1

    def _scan_whitespace(self, index: int, depth: int) -> int:
        start = index
        index += 1
        while index < self.length and self.source[index].isspace():
            index += 1
        self._emit(WHITESPACE, start, index, depth)
        return index

    def _scan_code(self, index: int, *, stop_at_template_brace: bool, depth: int) -> int:
        curly_depth = 0
        while index < self.length:
            char = self.source[index]
            if stop_at_template_brace and char == "}" and curly_depth == 0:
                return index
            start_index = index
            index = self._scan_step(index, depth)
            if char == "{":
                curly_depth += 1
            elif char == "}" and curly_depth > 0:
                curly_depth -= 1
            if index == start_index:
                index += 1
        return index

    def _scan_step(self, index: int, depth: int) -> int:
        char = self.source[index]
        if char.isspace():
            return self._scan_whitespace(index, depth)
        if self.source.startswith("//", index):
            return self._scan_line_comment(index, depth)
        if self.source.startswith("/*", index):
            return self._scan_block_comment(index, depth)
        if char in "'\"":
            return self._scan_quoted(index, depth)
        if char == "`":
            return self._scan_template(index, depth)
        if char == "/" and index + 1 < self.length and self.source[index + 1] not in "/*":
            if self._can_start_regex():
                regex_end = self._scan_regex(index, depth)
                if regex_end is not None:
                    return regex_end
        if is_identifier_start(char):
            return self._scan_identifier(index, depth)
        if char.isdigit() or (
            char == "." and index + 1 < self.length and self.source[index + 1].isdigit()
        ):
            return self._scan_number(index, depth)
        return self._scan_operator(index, depth)

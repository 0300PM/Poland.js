from __future__ import annotations

import argparse
import dataclasses
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import Sequence


@dataclasses.dataclass(frozen=True)
class Token:
    kind: str
    text: str
    start: int
    end: int


class PolandJSError(ValueError):
    pass


KEYWORDS: dict[str, str] = {
    "niech": "let",
    "stała": "const",
    "zmienna": "var",
    "funkcja": "function",
    "zwróć": "return",
    "jeśli": "if",
    "jeżeli": "if",
    "inaczej": "else",
    "dla": "for",
    "dopóki": "while",
    "wykonaj": "do",
    "wybierz": "switch",
    "przypadek": "case",
    "przerwij": "break",
    "kontynuuj": "continue",
    "spróbuj": "try",
    "przechwyć": "catch",
    "wreszcie": "finally",
    "rzuć": "throw",
    "klasa": "class",
    "rozszerza": "extends",
    "nowy": "new",
    "bieżący": "this",
    "rodzic": "super",
    "importuj": "import",
    "eksportuj": "export",
    "jako": "as",
    "asynchronicznie": "async",
    "czekaj": "await",
    "oddaj": "yield",
    "w": "in",
    "jestInstancją": "instanceof",
    "typ": "typeof",
    "bezWartości": "void",
    "usuń": "delete",
    "debuguj": "debugger",
    "wrazZ": "with",
    "prawda": "true",
    "fałsz": "false",
    "brak": "null",
    "niezdefiniowane": "undefined",
    "nieskończoność": "Infinity",
    "NieLiczba": "NaN",
    
    "nie": "!",
    "oraz": "&&",
    "lub": "||",
}



ENGLISH_KEYWORDS: dict[str, str] = {
    "let": "niech",
    "const": "stała",
    "var": "zmienna",
    "function": "funkcja",
    "return": "zwróć",
    "if": "jeśli",
    "else": "inaczej",
    "for": "dla",
    "while": "dopóki",
    "do": "wykonaj",
    "switch": "wybierz",
    "case": "przypadek",
    "default": "domyślnie",
    "break": "przerwij",
    "continue": "kontynuuj",
    "try": "spróbuj",
    "catch": "przechwyć",
    "finally": "wreszcie",
    "throw": "rzuć",
    "class": "klasa",
    "extends": "rozszerza",
    "new": "nowy",
    "this": "bieżący",
    "super": "rodzic",
    "import": "importuj",
    "export": "eksportuj",
    "true": "prawda",
    "false": "fałsz",
    "null": "brak",
    "in": "w",
    "instanceof": "jestInstancją",
    "typeof": "typ",
    "void": "bezWartości",
    "delete": "usuń",
    "debugger": "debuguj",
    "with": "wrazZ",
    "await": "czekaj",
    "yield": "oddaj",
    "async": "asynchronicznie",
}


GLOBAL_ALIASES: dict[str, str] = {
    "konsola": "console",
    "Matematyka": "Math",
    "Tekst": "String",
    "Liczba": "Number",
    "Tablica": "Array",
    "Obiekt": "Object",
    "Data": "Date",
    "Mapa": "Map",
    "Zbiór": "Set",
    "Obietnica": "Promise",
    "Błąd": "Error",
    "Wzorzec": "RegExp",
    "DaneJSON": "JSON",
    "globalnyObiekt": "globalThis",
    "Znacznik": "Symbol",
    "DużaLiczba": "BigInt",
    "SłabaMapa": "WeakMap",
    "SłabyZbiór": "WeakSet",
}



BUILTIN_MEMBER_ALIASES: dict[str, dict[str, str]] = {
    "konsola": {
        "wypisz": "log",
        "pisz": "log",
        "ostrzeż": "warn",
        "błąd": "error",
        "informacja": "info",
        "tabela": "table",
        "wyczyść": "clear",
        "grupuj": "group",
        "zakończGrupę": "groupEnd",
        "mierzCzas": "time",
        "zakończCzas": "timeEnd",
    },
    "Matematyka": {
        "pi": "PI",
        "e": "E",
        "losuj": "random",
        "bezwzględna": "abs",
        "zaokrąglij": "round",
        "podłoga": "floor",
        "sufit": "ceil",
        "pierwiastek": "sqrt",
        "maksimum": "max",
        "minimum": "min",
        "potęga": "pow",
        "sinus": "sin",
        "cosinus": "cos",
        "tangens": "tan",
        "logarytm": "log",
    },
    "DaneJSON": {
        "parsuj": "parse",
        "zapisz": "stringify",
    },
    "Data": {
        "teraz": "now",
    },
    "Obietnica": {
        "wszystkie": "all",
        "wszystkieRozstrzygnięte": "allSettled",
        "wyścig": "race",
        "rozstrzygnięta": "resolve",
        "odrzucona": "reject",
    },
    "Tablica": {
        "jestTablicą": "isArray",
        "z": "from",
    },
}



COMMON_MEMBER_ALIASES: dict[str, str] = {
    "długość": "length",
    "dodaj": "push",
    "usuńOstatni": "pop",
    "przesuń": "shift",
    "dodajNaPoczątku": "unshift",
    "mapuj": "map",
    "filtruj": "filter",
    "redukuj": "reduce",
    "znajdź": "find",
    "znajdźIndeks": "findIndex",
    "każdy": "every",
    "którykolwiek": "some",
    "dołącz": "join",
    "odwróć": "reverse",
    "posortuj": "sort",
    "zawiera": "includes",
    "wytnij": "slice",
    "podziel": "split",
    "przytnij": "trim",
    "naWielkieLitery": "toUpperCase",
    "naMałeLitery": "toLowerCase",
    "zastąp": "replace",
    "zacznijOd": "startsWith",
    "kończNa": "endsWith",
    "indeks": "indexOf",
}


STATEMENT_STARTERS = {
    "niech", "stała", "zmienna", "funkcja", "klasa", "jeśli", "jeżeli",
    "dla", "dopóki", "wybierz", "spróbuj", "rzuć", "zwróć", "eksportuj",
    "importuj", "przerwij", "kontynuuj", "wykonaj", "inaczej",
}

_MULTI_CHAR_OPERATORS = tuple(sorted({
    ">>>=", "**=", "&&=", "||=", "??=", "===", "!==", ">>>", "...",
    "<<=", ">>=", "=>", "?.", "??", "&&", "||", "**", "++", "--",
    "<=", ">=", "==", "!=", "+=", "-=", "*=", "/=", "%=", "&=",
    "|=", "^=", "<<", ">>",
}, key=len, reverse=True))


class _Scanner:
    def __init__(self, source: str) -> None:
        self.source = source
        self.length = len(source)
        self.tokens: list[Token] = []

    @staticmethod
    def _id_start(ch: str) -> bool:
        if ch in "_$":
            return True
        return ch.isalpha() or unicodedata.category(ch) == "Nl"

    @classmethod
    def _id_continue(cls, ch: str) -> bool:
        if cls._id_start(ch) or ch.isdigit() or ch in "\u200c\u200d":
            return True
        return unicodedata.category(ch) in {"Mn", "Mc", "Nd", "Pc"}

    def scan(self) -> list[Token]:
        self._scan_code(0, stop_at_template_brace=False)
        return self.tokens

    def _emit(self, kind: str, start: int, end: int) -> None:
        self.tokens.append(Token(kind, self.source[start:end], start, end))

    def _scan_quoted(self, i: int) -> int:
        quote = self.source[i]
        start = i
        i += 1
        while i < self.length:
            ch = self.source[i]
            if ch == "\\":
                i = min(self.length, i + 2)
                continue
            i += 1
            if ch == quote:
                break
        self._emit("literal", start, i)
        return i

    def _can_start_regex(self) -> bool:
        previous = next((t for t in reversed(self.tokens) if t.kind not in {"ws", "comment"}), None)
        if previous is None or previous.kind == "template_expr_start":
            return True
        if previous.kind in {"literal", "number", "regex", "template_text", "template_delim"}:
            return False
        if previous.kind == "identifier" and previous.text in {
            "zwróć", "rzuć", "przypadek", "nie", "oraz", "lub", "czekaj",
            "oddaj", "return", "throw", "case", "delete", "void", "typeof",
        }:
            return True
        if previous.text == ")":
            
            depth = 0
            significant = [t for t in self.tokens if t.kind not in {"ws", "comment"}]
            for pos in range(len(significant) - 1, -1, -1):
                token = significant[pos]
                if token.text == ")":
                    depth += 1
                elif token.text == "(":
                    depth -= 1
                    if depth == 0:
                        owner = significant[pos - 1].text if pos else ""
                        return owner in {"jeśli", "jeżeli", "dopóki", "dla", "przechwyć", "if", "while", "for", "catch"}
            return False
        return previous.text in {
            "(", "[", "{", ",", ":", ";", "=", "=>", "!", "?", "??",
            "||", "&&", "+", "-", "*", "%", "&", "|", "^", "~", "<", ">",
            "<=", ">=", "==", "===", "!=", "!==", "...",
        }

    def _scan_regex(self, i: int) -> int | None:
        start = i
        i += 1
        in_class = False
        escaped = False
        while i < self.length:
            ch = self.source[i]
            if ch in "\r\n":
                return None
            if escaped:
                escaped = False
                i += 1
                continue
            if ch == "\\":
                escaped = True
                i += 1
                continue
            if ch == "[":
                in_class = True
            elif ch == "]":
                in_class = False
            elif ch == "/" and not in_class:
                i += 1
                while i < self.length and self._id_continue(self.source[i]):
                    i += 1
                self._emit("regex", start, i)
                return i
            i += 1
        return None

    def _scan_template(self, i: int) -> int:
        self._emit("template_delim", i, i + 1)
        i += 1
        chunk_start = i
        while i < self.length:
            ch = self.source[i]
            if ch == "\\":
                i = min(self.length, i + 2)
                continue
            if ch == "`":
                if chunk_start < i:
                    self._emit("template_text", chunk_start, i)
                self._emit("template_delim", i, i + 1)
                return i + 1
            if ch == "$" and i + 1 < self.length and self.source[i + 1] == "{":
                if chunk_start < i:
                    self._emit("template_text", chunk_start, i)
                self._emit("template_expr_start", i, i + 2)
                i = self._scan_code(i + 2, stop_at_template_brace=True)
                if i < self.length and self.source[i] == "}":
                    self._emit("template_expr_end", i, i + 1)
                    i += 1
                chunk_start = i
                continue
            i += 1
        if chunk_start < self.length:
            self._emit("template_text", chunk_start, self.length)
        return self.length

    def _scan_code(self, i: int, *, stop_at_template_brace: bool) -> int:
        curly_depth = 0
        while i < self.length:
            ch = self.source[i]

            if stop_at_template_brace and ch == "}" and curly_depth == 0:
                return i

            if ch.isspace():
                start = i
                i += 1
                while i < self.length and self.source[i].isspace():
                    i += 1
                self._emit("ws", start, i)
                continue

            if self.source.startswith("//", i):
                start = i
                i += 2
                while i < self.length and self.source[i] not in "\r\n":
                    i += 1
                self._emit("comment", start, i)
                continue

            if self.source.startswith("/*", i):
                start = i
                end = self.source.find("*/", i + 2)
                i = self.length if end < 0 else end + 2
                self._emit("comment", start, i)
                continue

            if ch in "'\"":
                i = self._scan_quoted(i)
                continue

            if ch == "`":
                i = self._scan_template(i)
                continue

            if ch == "/" and i + 1 < self.length and self.source[i + 1] not in "/*":
                if self._can_start_regex():
                    regex_end = self._scan_regex(i)
                    if regex_end is not None:
                        i = regex_end
                        continue

            if self._id_start(ch):
                start = i
                i += 1
                while i < self.length and self._id_continue(self.source[i]):
                    i += 1
                self._emit("identifier", start, i)
                continue

            if ch.isdigit() or (ch == "." and i + 1 < self.length and self.source[i + 1].isdigit()):
                start = i
                i += 1
                while i < self.length:
                    c = self.source[i]
                    if c.isalnum() or c in "._":
                        i += 1
                        continue
                    if c in "+-" and i > start and self.source[i - 1] in "eE":
                        i += 1
                        continue
                    break
                self._emit("number", start, i)
                continue

            operator = next((op for op in _MULTI_CHAR_OPERATORS if self.source.startswith(op, i)), None)
            if operator is not None:
                
                if operator == "?." and i + 2 < self.length and self.source[i + 2].isdigit():
                    self._emit("punct", i, i + 1)
                    i += 1
                else:
                    self._emit("punct", i, i + len(operator))
                    i += len(operator)
                continue

            start = i
            i += 1
            self._emit("punct", start, i)
            if ch == "{":
                curly_depth += 1
            elif ch == "}" and curly_depth > 0:
                curly_depth -= 1

        return i


def _significant_helpers(tokens: Sequence[Token]) -> tuple[list[int], list[int], list[int], list[int]]:
    significant = [i for i, token in enumerate(tokens) if token.kind not in {"ws", "comment"}]
    previous = [-1] * len(tokens)
    following = [-1] * len(tokens)
    last = -1
    for i in range(len(tokens)):
        previous[i] = last
        if tokens[i].kind not in {"ws", "comment"}:
            last = i
    nxt = -1
    for i in range(len(tokens) - 1, -1, -1):
        following[i] = nxt
        if tokens[i].kind not in {"ws", "comment"}:
            nxt = i
    positions = [-1] * len(tokens)
    for pos, token_i in enumerate(significant):
        positions[token_i] = pos
    return significant, previous, following, positions


def _matching_delimiters(tokens: Sequence[Token], significant: Sequence[int]) -> dict[int, int]:
    pairs: dict[int, int] = {}
    stack: list[int] = []
    opens = {"(": ")", "[": "]", "{": "}"}
    closes = {value: key for key, value in opens.items()}
    for i in significant:
        token = tokens[i]
        if token.kind != "punct":
            continue
        if token.text in opens:
            stack.append(i)
        elif token.text in closes and stack and tokens[stack[-1]].text == closes[token.text]:
            opening = stack.pop()
            pairs[opening] = i
            pairs[i] = opening
    return pairs


def _class_body_before(
    open_i: int,
    tokens: Sequence[Token],
    significant: Sequence[int],
    positions: Sequence[int],
    pairs: dict[int, int],
) -> bool:
    pos = positions[open_i] - 1
    while pos >= 0:
        i = significant[pos]
        token = tokens[i]
        if token.kind == "punct" and token.text in {")", "]"}:
            opening = pairs.get(i)
            if opening is not None and opening < i:
                pos = positions[opening] - 1
                continue
        if token.text in {";", "=>"}:
            return False
        
        if token.kind == "punct" and token.text in {"{", "}"}:
            return False
        if token.kind == "identifier" and token.text == "funkcja":
            return False
        if token.kind == "identifier" and token.text == "klasa":
            return True
        pos -= 1
    return False


def _classify_brace(
    open_i: int,
    tokens: Sequence[Token],
    previous: Sequence[int],
    significant: Sequence[int],
    positions: Sequence[int],
    pairs: dict[int, int],
    frames: Sequence[tuple[int, str]],
) -> str:
    prev_i = previous[open_i]
    prev_text = tokens[prev_i].text if prev_i >= 0 else ""

    
    if prev_i >= 0 and prev_text == ")":
        paren_open = pairs.get(prev_i)
        owner_i = previous[paren_open] if paren_open is not None else -1
        if owner_i >= 0 and tokens[owner_i].text == "wybierz":
            return "switch"
        if owner_i >= 0 and tokens[owner_i].text in {
            "jeśli", "jeżeli", "dla", "dopóki", "przechwyć",
        }:
            return "block"

    
    if prev_text in {
        "=", "(", "[", ",", ":", "?", "zwróć", "rzuć", "oddaj",
        "stała", "niech", "zmienna", "domyślnie", "czekaj",
    }:
        if prev_text == ":" and frames and frames[-1][1] == "switch":
            return "block"
        return "object"

    if _class_body_before(open_i, tokens, significant, positions, pairs):
        return "class"

    return "block"


def _brace_contexts(
    tokens: Sequence[Token],
    previous: Sequence[int],
    significant: Sequence[int],
    positions: Sequence[int],
    pairs: dict[int, int],
) -> list[tuple[tuple[int, str], ...]]:
    frames: list[tuple[int, str]] = []
    at: list[tuple[tuple[int, str], ...]] = [()] * len(tokens)
    for i, token in enumerate(tokens):
        if token.kind == "punct" and token.text == "{":
            kind = _classify_brace(i, tokens, previous, significant, positions, pairs, frames)
            frames.append((i, kind))
        elif token.kind == "punct" and token.text == "}":
            if frames:
                frames.pop()
        at[i] = tuple(frames)
    return at


def _has_newline_between(source: str, tokens: Sequence[Token], left: int, right: int) -> bool:
    if left < 0:
        return False
    return "\n" in source[tokens[left].end:tokens[right].start] or "\r" in source[tokens[left].end:tokens[right].start]


def _member_start(
    i: int,
    source: str,
    tokens: Sequence[Token],
    previous: Sequence[int],
    frames_at: Sequence[tuple[tuple[int, str], ...]],
) -> bool:
    frames = frames_at[i]
    if not frames or frames[-1][1] not in {"object", "class"}:
        return False
    prev_i = previous[i]
    if prev_i < 0:
        return True
    prev_text = tokens[prev_i].text
    if prev_text in {"{", ",", ";", "}"}:
        return True
    if frames[-1][1] == "class" and _has_newline_between(source, tokens, prev_i, i):
        return True
    
    if prev_text in {"statyczna", "asynchronicznie", "pobierz", "ustaw"}:
        return True
    return False


def _member_name_position(
    i: int,
    source: str,
    tokens: Sequence[Token],
    previous: Sequence[int],
    following: Sequence[int],
    frames_at: Sequence[tuple[tuple[int, str], ...]],
) -> bool:
    if not _member_start(i, source, tokens, previous, frames_at):
        return False
    next_i = following[i]
    if next_i < 0:
        return False
    next_text = tokens[next_i].text
    if next_text in {"(", ":", "=", ";"}:
        return True
    frames = frames_at[i]
    return frames[-1][1] == "class" and next_text in {"[", "#"}


def _is_direct_member(i: int, tokens: Sequence[Token], previous: Sequence[int]) -> bool:
    prev_i = previous[i]
    return prev_i >= 0 and tokens[prev_i].kind == "punct" and tokens[prev_i].text in {".", "?."}


def _inside_for_header(
    i: int,
    tokens: Sequence[Token],
    previous: Sequence[int],
    significant: Sequence[int],
    positions: Sequence[int],
    pairs: dict[int, int],
) -> bool:
    pos = positions[i] - 1
    while pos >= 0:
        token_i = significant[pos]
        token = tokens[token_i]
        if token.kind == "punct" and token.text == ")":
            
            opening = pairs.get(token_i)
            if opening is not None:
                pos = positions[opening] - 1
                continue
        if token.kind == "punct" and token.text == "(":
            owner_i = previous[token_i]
            return owner_i >= 0 and tokens[owner_i].text == "dla"
        if token.text in {";", "{"}:
            return False
        pos -= 1
    return False


def _inside_module_declaration(
    i: int,
    tokens: Sequence[Token],
    significant: Sequence[int],
    positions: Sequence[int],
) -> bool:
    pos = positions[i] - 1
    while pos >= 0:
        token = tokens[significant[pos]]
        if token.text == ";":
            return False
        if token.kind == "identifier" and token.text in {"importuj", "eksportuj"}:
            return True
        if token.kind == "identifier" and token.text in STATEMENT_STARTERS:
            return False
        if token.text == "=>":
            return False
        pos -= 1
    return False


def _is_property_key(i: int, tokens: Sequence[Token], following: Sequence[int]) -> bool:
    next_i = following[i]
    return next_i >= 0 and tokens[next_i].kind == "punct" and tokens[next_i].text == ":"


def _location(source: str, index: int) -> tuple[int, int]:
    line = source.count("\n", 0, index) + 1
    previous_newline = source.rfind("\n", 0, index)
    return line, index - previous_newline


def _raise_english_keyword(source: str, token: Token, polish: str) -> None:
    line, column = _location(source, token.start)
    raise PolandJSError(
        f"angielskie słowo kluczowe {token.text!r} w wierszu {line}, kolumna {column}; "
        f"użyj polskiego odpowiednika {polish!r}"
    )


def _validate_polish_only(
    source: str,
    tokens: Sequence[Token],
    previous: Sequence[int],
    following: Sequence[int],
    significant: Sequence[int],
    positions: Sequence[int],
    pairs: dict[int, int],
    frames_at: Sequence[tuple[tuple[int, str], ...]],
) -> None:
    for i, token in enumerate(tokens):
        if token.kind != "identifier":
            continue
        word = token.text
        if _is_direct_member(i, tokens, previous) or (previous[i] >= 0 and tokens[previous[i]].text == "#"):
            continue

        
        if word == "default" and frames_at[i] and frames_at[i][-1][1] == "switch":
            _raise_english_keyword(source, token, "domyślnie")

        
        
        if word == "constructor" and frames_at[i] and frames_at[i][-1][1] == "class":
            next_i = following[i]
            if next_i >= 0 and tokens[next_i].text == "(":
                _raise_english_keyword(source, token, "konstruktor")

        if _is_property_key(i, tokens, following) or _member_name_position(
            i, source, tokens, previous, following, frames_at
        ):
            continue

        if word in ENGLISH_KEYWORDS:
            _raise_english_keyword(source, token, ENGLISH_KEYWORDS[word])

        
        if word in {"from", "as"} and _inside_module_declaration(i, tokens, significant, positions):
            _raise_english_keyword(source, token, "z" if word == "from" else "jako")
        if word == "of" and _inside_for_header(i, tokens, previous, significant, positions, pairs):
            _raise_english_keyword(source, token, "z")
        if word in {"get", "set"} and _member_start(i, source, tokens, previous, frames_at):
            next_i = following[i]
            if next_i >= 0 and tokens[next_i].kind == "identifier":
                _raise_english_keyword(source, token, "pobierz" if word == "get" else "ustaw")
        if word == "static" and _member_start(i, source, tokens, previous, frames_at):
            next_i = following[i]
            if next_i >= 0 and tokens[next_i].text not in {"(", "=", ":", ";"}:
                _raise_english_keyword(source, token, "statyczna")
        if word == "constructor" and frames_at[i] and frames_at[i][-1][1] == "class":
            next_i = following[i]
            if next_i >= 0 and tokens[next_i].text == "(":
                _raise_english_keyword(source, token, "konstruktor")
        if word == "async":
            
            
            next_i = following[i]
            prev_i = previous[i]
            if next_i >= 0 and (
                tokens[next_i].text == "function"
                or tokens[next_i].text == "("
                or (frames_at[i] and _member_start(i, source, tokens, previous, frames_at))
            ):
                _raise_english_keyword(source, token, "asynchronicznie")


def _translate_identifier(
    i: int,
    source: str,
    tokens: Sequence[Token],
    previous: Sequence[int],
    following: Sequence[int],
    significant: Sequence[int],
    positions: Sequence[int],
    pairs: dict[int, int],
    frames_at: Sequence[tuple[tuple[int, str], ...]],
) -> str | None:
    token = tokens[i]
    word = token.text
    prev_i = previous[i]
    next_i = following[i]
    frames = frames_at[i]
    top_kind = frames[-1][1] if frames else ""

    
    
    if _is_direct_member(i, tokens, previous):
        receiver_i = previous[previous[i]] if previous[i] >= 0 else -1
        receiver = tokens[receiver_i].text if receiver_i >= 0 else ""
        specific = BUILTIN_MEMBER_ALIASES.get(receiver, {})
        if word in specific:
            return specific[word]
        return COMMON_MEMBER_ALIASES.get(word)

    
    is_key = _is_property_key(i, tokens, following)

    if word == "domyślnie":
        if prev_i >= 0 and tokens[prev_i].text == "eksportuj":
            return "default"
        if top_kind == "switch" and next_i >= 0 and tokens[next_i].text == ":":
            return "default"
        return None

    if is_key:
        return None

    if word == "z":
        if _inside_for_header(i, tokens, previous, significant, positions, pairs):
            return "of"
        if _inside_module_declaration(i, tokens, significant, positions):
            return "from"
        return None

    if word == "konstruktor":
        if top_kind == "class" and _member_start(i, source, tokens, previous, frames_at):
            if next_i >= 0 and tokens[next_i].text == "(":
                return "constructor"
        return None

    if word in {"pobierz", "ustaw"}:
        if top_kind in {"object", "class"} and _member_start(i, source, tokens, previous, frames_at):
            if next_i >= 0 and tokens[next_i].text != "(":
                if tokens[next_i].kind in {"identifier", "literal"} or tokens[next_i].text in {"[", "#"}:
                    return "get" if word == "pobierz" else "set"
        return None

    if word == "statyczna":
        if top_kind == "class" and _member_start(i, source, tokens, previous, frames_at):
            if next_i >= 0 and tokens[next_i].text not in {"(", "=", ":", ";"}:
                return "static"
        return None

    if word == "asynchronicznie":
        if _member_name_position(i, source, tokens, previous, following, frames_at):
            return None
        if top_kind in {"object", "class"} and _member_start(i, source, tokens, previous, frames_at):
            if next_i >= 0 and tokens[next_i].kind == "identifier":
                after_name = following[next_i]
                if after_name >= 0 and tokens[after_name].text in {"(", "=", ";"}:
                    return "async"
        return "async"

    if _member_name_position(i, source, tokens, previous, following, frames_at):
        return None

    if word in KEYWORDS:
        return KEYWORDS[word]
    if word in GLOBAL_ALIASES:
        return GLOBAL_ALIASES[word]
    return None


def transpile(source: str, *, strict_polish: bool = True) -> str:
    tokens = _Scanner(source).scan()
    significant, previous, following, positions = _significant_helpers(tokens)
    pairs = _matching_delimiters(tokens, significant)
    frames_at = _brace_contexts(tokens, previous, significant, positions, pairs)

    if strict_polish:
        _validate_polish_only(
            source, tokens, previous, following, significant, positions, pairs, frames_at
        )

    output: list[str] = []
    for i, token in enumerate(tokens):
        if token.kind == "identifier":
            translated = _translate_identifier(
                i, source, tokens, previous, following, significant, positions, pairs, frames_at
            )
            output.append(token.text if translated is None else translated)
        else:
            output.append(token.text)
    return "".join(output)


def _read_source(path: str) -> tuple[str, Path | None]:
    if path == "-":
        return sys.stdin.read(), None
    source_path = Path(path).resolve()
    return source_path.read_text(encoding="utf-8"), source_path


def _write_output(text: str, destination: str | None) -> None:
    if destination:
        Path(destination).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


def _run_node(source: str, source_path: Path | None, arguments: Sequence[str]) -> int:
    node = shutil.which("node")
    if node is None:
        print("Nie znaleziono Node.js. Zainstaluj Node.js albo użyj polecenia `kompiluj`.", file=sys.stderr)
        return 2

    directory = source_path.parent if source_path else Path.cwd()
    js = transpile(source)
    temp_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".mjs", prefix=".poland-js-", dir=directory,
            encoding="utf-8", delete=False,
        ) as handle:
            handle.write(js)
            temp_name = handle.name
        completed = subprocess.run([node, temp_name, *arguments], cwd=directory, check=False)
        return completed.returncode
    finally:
        if temp_name:
            try:
                Path(temp_name).unlink()
            except OSError:
                pass


def _print_map() -> None:
    rows = [
        ("niech", "let"), ("stała", "const"), ("zmienna", "var"),
        ("funkcja", "function"), ("zwróć", "return"), ("jeśli / jeżeli", "if"),
        ("inaczej", "else"), ("dla", "for"), ("dopóki", "while"),
        ("wykonaj", "do"), ("wybierz / przypadek / domyślnie", "switch / case / default"),
        ("spróbuj / przechwyć / wreszcie", "try / catch / finally"),
        ("rzuć", "throw"), ("klasa / rozszerza", "class / extends"),
        ("nowy / bieżący / rodzic", "new / this / super"),
        ("importuj / eksportuj / jako", "import / export / as"),
        ("z", "from w imporcie; of w pętli dla...z"),
        ("w / jestInstancją / typ", "in / instanceof / typeof"),
        ("prawda / fałsz / brak", "true / false / null"),
        ("nie / oraz / lub", "! / && / ||"),
        ("asynchronicznie / czekaj / oddaj", "async / await / yield"),
        ("pobierz / ustaw / statyczna", "get / set / static (kontekstowo)"),
    ]
    print("Poland.js — skrócona mapa składni\n")
    for polish, javascript in rows:
        print(f"  {polish:<42} → {javascript}")
    print("\nPozostałe aliasy globali i metod są opisane w README.md.")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="poland-js",
        description="Transpiler polskiej składni JavaScriptu do standardowego JavaScriptu.",
    )
    subparsers = parser.add_subparsers(dest="command")

    compile_parser = subparsers.add_parser("kompiluj", help="przetłumacz plik .pjs na JavaScript")
    compile_parser.add_argument("źródło", help="plik wejściowy .pjs albo - dla stdin")
    compile_parser.add_argument("-o", "--wyjście", dest="output", help="plik wynikowy; bez opcji wynik trafia na stdout")
    compile_parser.add_argument("--luźno", action="store_true", help="pozwól na angielskie słowa kluczowe JS")

    run_parser = subparsers.add_parser("uruchom", help="przetłumacz i uruchom plik przez Node.js")
    run_parser.add_argument("źródło", help="plik wejściowy .pjs")
    run_parser.add_argument("argumenty", nargs=argparse.REMAINDER, help="argumenty przekazywane programowi po --")
    run_parser.add_argument("--luźno", action="store_true", help="pozwól na angielskie słowa kluczowe JS")

    subparsers.add_parser("mapa", help="pokaż skróconą mapę słów kluczowych")

    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    if args.command == "mapa":
        _print_map()
        return 0

    try:
        source, source_path = _read_source(args.źródło)
        strict = not getattr(args, "luźno", False)
        if args.command == "kompiluj":
            _write_output(transpile(source, strict_polish=strict), args.output)
            return 0
        if args.command == "uruchom":
            program_args = list(args.argumenty)
            if program_args and program_args[0] == "--":
                program_args.pop(0)
            return _run_node(source, source_path, program_args)
    except (OSError, PolandJSError) as error:
        print(f"Poland.js: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

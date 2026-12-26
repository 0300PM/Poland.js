from __future__ import annotations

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

CONTEXTUAL_KEYWORDS: dict[str, str] = {
    "domyślnie": "default",
    "konstruktor": "constructor",
    "pobierz": "get",
    "ustaw": "set",
    "statyczna": "static",
    "z": "of",
}

CONTEXTUAL_KEYWORD_WORDS = frozenset(CONTEXTUAL_KEYWORDS)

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
    "undefined": "niezdefiniowane",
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
    "NaN": "NieLiczba",
    "Infinity": "nieskończoność",
}

MODULE_CONTEXTUAL_ENGLISH: dict[str, str] = {
    "from": "z",
    "as": "jako",
}

FOR_HEADER_ENGLISH = {"of": "z"}

MEMBER_CONTEXTUAL_ENGLISH: dict[str, str] = {
    "get": "pobierz",
    "set": "ustaw",
    "static": "statyczna",
}

CONSTRUCTOR_ENGLISH = "constructor"
CONSTRUCTOR_POLISH = "konstruktor"
DEFAULT_ENGLISH = "default"
DEFAULT_POLISH = "domyślnie"

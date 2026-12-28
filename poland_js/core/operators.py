from __future__ import annotations

MULTI_CHAR_OPERATORS: tuple[str, ...] = (
    ">>>=",
    "**=",
    "&&=",
    "||=",
    "??=",
    "===",
    "!==",
    ">>>",
    "...",
    "<<=",
    ">>=",
    "=>",
    "?.",
    "??",
    "&&",
    "||",
    "**",
    "++",
    "--",
    "<=",
    ">=",
    "==",
    "!=",
    "+=",
    "-=",
    "*=",
    "/=",
    "%=",
    "&=",
    "|=",
    "^=",
    "<<",
    ">>",
)

OPEN_TO_CLOSE = {"(": ")", "[": "]", "{": "}"}
CLOSE_TO_OPEN = {")": "(", "]": "[", "}": "{"}

REGEX_PRECEDING_KEYWORDS = frozenset(
    {
        "zwróć",
        "rzuć",
        "przypadek",
        "nie",
        "oraz",
        "lub",
        "czekaj",
        "oddaj",
        "return",
        "throw",
        "case",
        "delete",
        "void",
        "typeof",
        "in",
        "instanceof",
        "new",
        "do",
        "else",
        "inaczej",
        "yield",
        "await",
        "of",
        "from",
        "as",
        "default",
        "domyślnie",
        "typ",
        "bezWartości",
        "usuń",
        "jestInstancją",
    }
)

REGEX_PRECEDING_PUNCTUATION = frozenset(
    {
        "(",
        "[",
        "{",
        ",",
        ":",
        ";",
        "=",
        "=>",
        "!",
        "?",
        "??",
        "||",
        "&&",
        "+",
        "-",
        "*",
        "%",
        "&",
        "|",
        "^",
        "~",
        "<",
        ">",
        "<=",
        ">=",
        "==",
        "===",
        "!=",
        "!==",
        "...",
        "**",
        "??=",
        "&&=",
        "||=",
        "+=",
        "-=",
        "*=",
        "/=",
        "%=",
        "<<",
        ">>",
        ">>>",
        "<<=",
        ">>=",
        ">>>=",
    }
)

REGEX_PRECEDING_PAREN_OWNERS = frozenset(
    {"jeśli", "jeżeli", "dopóki", "dla", "przechwyć", "if", "while", "for", "catch", "with", "wrazZ"}
)

REGEX_FORBIDDEN_PREDECESSOR_KINDS = frozenset(
    {"literal", "number", "regex", "template_text", "template_delim", "private_name"}
)

STATEMENT_STARTERS = frozenset(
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
    }
)

OPERATORS_BY_LENGTH: tuple[frozenset[str], ...] = tuple(
    frozenset(operator for operator in MULTI_CHAR_OPERATORS if len(operator) == length)
    for length in (4, 3, 2)
)

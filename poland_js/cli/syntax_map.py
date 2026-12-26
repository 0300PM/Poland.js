from __future__ import annotations

SYNTAX_MAP_ROWS: tuple[tuple[str, str], ...] = (
    ("niech", "let"),
    ("stała", "const"),
    ("zmienna", "var"),
    ("funkcja", "function"),
    ("zwróć", "return"),
    ("jeśli / jeżeli", "if"),
    ("inaczej", "else"),
    ("dla", "for"),
    ("dopóki", "while"),
    ("wykonaj", "do"),
    ("wybierz / przypadek / domyślnie", "switch / case / default"),
    ("spróbuj / przechwyć / wreszcie", "try / catch / finally"),
    ("rzuć", "throw"),
    ("klasa / rozszerza", "class / extends"),
    ("nowy / bieżący / rodzic", "new / this / super"),
    ("importuj / eksportuj / jako", "import / export / as"),
    ("z", "from w imporcie; of w pętli dla...z"),
    ("w / jestInstancją / typ", "in / instanceof / typeof"),
    ("prawda / fałsz / brak", "true / false / null"),
    ("nie / oraz / lub", "! / && / ||"),
    ("asynchronicznie / czekaj / oddaj", "async / await / yield"),
    ("pobierz / ustaw / statyczna", "get / set / static (kontekstowo)"),
)


def format_syntax_map() -> str:
    lines = ["Poland.js — skrócona mapa składni", ""]
    lines.extend(f"  {polish:<42} → {javascript}" for polish, javascript in SYNTAX_MAP_ROWS)
    lines.append("")
    lines.append("Pozostałe aliasy globali i metod są opisane w README.md.")
    return "\n".join(lines)

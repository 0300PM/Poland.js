# API Pythona

## `transpile(source, *, strict_polish=True)`

Funkcja `poland_js.transpile` przetwarza tekst źródłowy w składni Poland.js na JavaScript.

```python
from poland_js import transpile

kod = transpile('stała x = 1; konsola.wypisz(x);')
# 'const x = 1; console.log(x);'
```

Parametry:

| Parametr | Typ | Domyślnie | Opis |
|---|---|---|---|
| `source` | `str` | — | Tekst źródłowy w składni Poland.js |
| `strict_polish` | `bool` | `True` | Odrzuca angielskie słowa kluczowe użyte jako składnia |

Wyjątki:

| Wyjątek | Kiedy |
|---|---|
| `PolandJSSyntaxError` | Błąd składni wykryty przez skaner |
| `PolandJSTranslationError` | Angielskie słowo kluczowe w trybie ścisłym |
| `PolandJSError` | Klasa bazowa pozostałych błędów |

## `poland_js.main(argv=None)`

Punkt wejścia CLI. Zwraca kod wyjścia procesu (`int`). Dostępny również przez `python poland_js.py`.

## Moduły

| Moduł | Odpowiedzialność |
|---|---|
| `poland_js.core.scanner` | Skanowanie tekstu na tokeny: literały, komentarze, wyrażenia regularne, szablony |
| `poland_js.core.token_stream` | Indeksy poprzednich i następnych tokenów znaczących |
| `poland_js.core.frames` | Klasyfikacja nawiasów klamrowych: klasa, obiekt, blok, `switch` |
| `poland_js.core.context` | Kontekst tłumaczenia: pozycje, deklaracje modułów, nagłówki pętli |
| `poland_js.tables.*` | Tabele słów kluczowych, aliasów globali i metod |
| `poland_js.translation.*` | Tłumaczenie identyfikatorów, słów kontekstowych i walidacja trybu ścisłego |
| `poland_js.cli.*` | Interfejs wiersza poleceń i uruchamianie przez Node.js |

## Przepływ przetwarzania

```text
source
  │
  ▼
Scanner.scan() ──► tokeny
  │
  ▼
TokenStream ──► relacje między tokenami
  │
  ▼
build_frame_map() ──► kontekst nawiasów
  │
  ▼
validate_strict() (opcjonalnie)
  │
  ▼
translate_identifier() ──► JavaScript
```

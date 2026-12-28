# Poland.js

Poland.js to transpiler źródło-na-źródło napisany w Pythonie. Tłumaczy wybraną polską składnię JavaScriptu na standardowy JavaScript, który jest następnie uruchamiany przez środowisko JavaScript, np. Node.js. Poland.js nie zawiera własnego interpretera.

## Wymagania

- Python 3.10 lub nowszy
- Node.js — wymagany tylko dla polecenia `uruchom`

## Instalacja

```sh
pip install -e .
```

Po instalacji dostępne jest polecenie `poland-js`. Można też uruchamiać bez instalacji:

```sh
python poland_js.py uruchom example.pjs
```

## Użycie

```sh
python poland_js.py uruchom example.pjs
python poland_js.py kompiluj example.pjs -o example.js
python poland_js.py mapa
python -m unittest discover -s tests -v
```

`kompiluj` zapisuje przetłumaczony JavaScript na standardowe wyjście, chyba że podano `-o`. Ścieżka `-` oznacza odczyt ze standardowego wejścia.

Domyślnie surowe angielskie słowa kluczowe użyte jako składnia są odrzucane. Opcja `--luźno` wyłącza tę kontrolę:

```sh
python poland_js.py kompiluj source.pjs --luźno -o output.js
```

## Przykłady

Katalog `examples/` zawiera programy w składni Poland.js, a katalog `examples/html/` — gotowe strony HTML, które pokazują tę samą składnię w przeglądarce.

```sh
python poland_js.py uruchom examples/01-podstawy.pjs
```

| Plik | Temat |
|---|---|
| `examples/01-podstawy.pjs` | zmienne, funkcje, warunki |
| `examples/02-petle.pjs` | pętle `dla`, `dopóki`, `wykonaj` |
| `examples/03-klasy.pjs` | klasy, dziedziczenie, `bieżący` |
| `examples/04-tablice.pjs` | metody tablic |
| `examples/05-teksty.pjs` | operacje na tekście |
| `examples/06-obiekty.pjs` | obiekty, destrukturyzacja, `usuń` |
| `examples/07-wyjatki.pjs` | `spróbuj`, `przechwyć`, `wreszcie` |
| `examples/08-asynchronicznie.pjs` | `asynchronicznie`, `czekaj`, `Obietnica` |
| `examples/09-zbiorcze.pjs` | `Mapa`, `Zbiór`, generatory |
| `examples/10-moduly.pjs` | `importuj`, `eksportuj` |

Strony HTML w `examples/html/` zawierają źródło, przetłumaczony JavaScript i wynik działania programu:

| Strona | Temat |
|---|---|
| `examples/html/01-podstawy.html` | zmienne, funkcje, warunki |
| `examples/html/02-petle.html` | pętle i licznik |
| `examples/html/03-klasy.html` | klasa, dziedziczenie, `bieżący` |
| `examples/html/04-tablice.html` | metody tablic |
| `examples/html/05-teksty.html` | operacje na tekście |

## Składnia

| Poland.js | JavaScript |
|---|---|
| `niech`, `stała`, `zmienna` | `let`, `const`, `var` |
| `funkcja`, `zwróć` | `function`, `return` |
| `jeśli` lub `jeżeli`, `inaczej` | `if`, `else` |
| `dla`, `dopóki`, `wykonaj` | `for`, `while`, `do` |
| `wybierz`, `przypadek`, `domyślnie` | `switch`, `case`, `default` |
| `przerwij`, `kontynuuj` | `break`, `continue` |
| `spróbuj`, `przechwyć`, `wreszcie`, `rzuć` | `try`, `catch`, `finally`, `throw` |
| `klasa`, `rozszerza`, `nowy` | `class`, `extends`, `new` |
| `bieżący`, `rodzic` | `this`, `super` |
| `importuj`, `eksportuj`, `jako` | `import`, `export`, `as` |
| `z` | `from` w deklaracjach modułów; `of` w pętli `dla` |
| `w`, `jestInstancją` | `in`, `instanceof` |
| `typ`, `bezWartości`, `usuń` | `typeof`, `void`, `delete` |
| `prawda`, `fałsz`, `brak` | `true`, `false`, `null` |
| `nie`, `oraz`, `lub` | `!`, `&&`, `||` |
| `asynchronicznie`, `czekaj`, `oddaj` | `async`, `await`, `yield` |
| `pobierz`, `ustaw`, `statyczna` | gettery, settery i `static` w ciele klasy lub obiektu |
| `debuguj`, `wrazZ` | `debugger`, `with` |

Operatory symboliczne, takie jak `+`, `===`, `=>`, `?.`, `??` i `...`, pozostają bez zmian. Token `z` jest kontekstowy: w importach i eksportach oznacza `from`, a w pętli `dla` — `of`.

Pełna lista słów kluczowych, aliasów globali i metod znajduje się w [docs/syntax-reference.md](docs/syntax-reference.md).

## Polskie aliasy API

Transpiler rozpoznaje aliasy wybranych globali JavaScriptu, m.in. `konsola`, `Matematyka`, `Tekst`, `Liczba`, `Tablica`, `Obiekt`, `Data`, `Mapa`, `Zbiór`, `Obietnica`, `Błąd`, `Wzorzec` i `DaneJSON`. Przykłady: `konsola.wypisz()` → `console.log()`, `Matematyka.potęga()` → `Math.pow()`, `lista.dodaj()` → `lista.push()`.

Aliasy obejmują też `prawda`, `fałsz`, `brak`, `niezdefiniowane`, `nieskończoność` i `NieLiczba`. Standardowe nazwy JavaScriptu pozostają dostępne. Wspólne aliasy metod po kropce mogą zmienić nazwę właściwości użytkownika o tej samej pisowni; dostęp do dokładnej nazwy zapewnia notacja nawiasowa, np. `obiekt["dodaj"]`.

## Zakres

Transpiler tokenizuje źródło i tłumaczy obsługiwane identyfikatory. Zachowuje łańcuchy znaków, komentarze, wyrażenia regularne i tekst szablonów; tłumaczy kod wewnątrz `${...}`. Nie jest pełnym parserem ECMAScript. TypeScript, JSX i eksperymentalne rozszerzenia JavaScriptu są poza zakresem. Do walidacji wygenerowanego JavaScriptu można użyć Node.js.

## Dokumentacja

- [docs/syntax-reference.md](docs/syntax-reference.md) — pełna mapa składni i aliasów
- [docs/api.md](docs/api.md) — API Pythona i opis modułów
- [docs/architecture.md](docs/architecture.md) — architektura i przepływ danych

## Pliki projektu

- `poland_js.py` — punkt wejścia CLI
- `poland_js/` — pakiet transpilera
- `example.pjs` — przykładowy program
- `examples/` — przykłady `.pjs` i strony HTML
- `tests/` — testy jednostkowe
- `docs/` — dokumentacja
- `pyproject.toml` — metadane pakietu Python

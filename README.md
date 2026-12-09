# Poland.js

Poland.js is a Python source-to-source transpiler. It translates selected Polish syntax for JavaScript into standard JavaScript, which is then executed by a JavaScript runtime such as Node.js. Poland.js does not include a separate interpreter.

## Requirements

- Python 3.10 or later
- Node.js, required only for the `uruchom` command

## Usage

Run these commands from the project directory:

```sh
python3 poland_js.py uruchom example.pjs
python3 poland_js.py kompiluj example.pjs -o example.js
python3 poland_js.py mapa
python3 -m unittest discover -s tests -v
```

`kompiluj` writes translated JavaScript to standard output unless `-o` is specified. Use `-` as the input path to read source from standard input.

By default, raw English JavaScript keywords used as syntax are rejected. The `--luźno` option disables this check:

```sh
python3 poland_js.py kompiluj source.pjs --luźno -o output.js
```

## Syntax mapping

| Poland.js syntax | JavaScript |
|---|---|
| `niech`, `stała`, `zmienna` | `let`, `const`, `var` |
| `funkcja`, `zwróć` | `function`, `return` |
| `jeśli` or `jeżeli`, `inaczej` | `if`, `else` |
| `dla`, `dopóki`, `wykonaj` | `for`, `while`, `do` |
| `wybierz`, `przypadek`, `domyślnie` | `switch`, `case`, `default` |
| `przerwij`, `kontynuuj` | `break`, `continue` |
| `spróbuj`, `przechwyć`, `wreszcie`, `rzuć` | `try`, `catch`, `finally`, `throw` |
| `klasa`, `rozszerza`, `nowy` | `class`, `extends`, `new` |
| `bieżący`, `rodzic` | `this`, `super` |
| `importuj`, `eksportuj`, `jako` | `import`, `export`, `as` |
| `z` | `from` in module declarations; `of` in `dla` loops |
| `w`, `jestInstancją` | `in`, `instanceof` |
| `typ`, `bezWartości`, `usuń` | `typeof`, `void`, `delete` |
| `prawda`, `fałsz`, `brak` | `true`, `false`, `null` |
| `nie`, `oraz`, `lub` | `!`, `&&`, `||` |
| `asynchronicznie`, `czekaj`, `oddaj` | `async`, `await`, `yield` |
| `pobierz`, `ustaw`, `statyczna` | getters, setters, and `static` in object/class bodies |
| `debuguj`, `wrazZ` | `debugger`, `with` |

Symbolic operators such as `+`, `===`, `=>`, `?.`, `??`, and `...` are unchanged. The token `z` is context-sensitive: it maps to `from` in imports/exports and to `of` in a `dla` loop.

## Polish API aliases

The transpiler recognizes aliases for selected JavaScript globals, including `konsola`, `Matematyka`, `Tekst`, `Liczba`, `Tablica`, `Obiekt`, `Data`, `Mapa`, `Zbiór`, `Obietnica`, `Błąd`, `Wzorzec`, and `DaneJSON`. Examples include `konsola.wypisz()` → `console.log()`, `Matematyka.potęga()` → `Math.pow()`, and `lista.dodaj()` → `lista.push()`.

Aliases are also provided for `prawda`, `fałsz`, `brak`, `niezdefiniowane`, `nieskończoność`, and `NieLiczba`. Standard JavaScript names remain available. Common method aliases after a dot can rename a user-defined property with the same spelling; use bracket notation such as `obiekt["dodaj"]` to access that exact property.

## Scope

The transpiler tokenizes source and translates supported identifiers. It preserves strings, comments, regular expressions, and template text; it translates code inside `${...}` template expressions. It is not a complete ECMAScript parser. TypeScript, JSX, and experimental JavaScript extensions are outside its scope. Node.js can be used to validate the generated JavaScript.

## Project files

- `poland_js.py` — transpiler and command-line interface
- `example.pjs` — sample program
- `tests/test_poland_js.py` — automated tests
- `pyproject.toml` — Python package metadata

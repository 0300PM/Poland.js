# Architektura Poland.js

Poland.js jest transpilerem źródło-na-źródło. Nie buduje drzewa składniowego — dzieli tekst na tokeny, klasyfikuje kontekst nawiasów i podmienia identyfikatory na ich odpowiedniki w JavaScripcie, zachowując resztę tekstu bez zmian.

## Etapy przetwarzania

1. **Skanowanie** (`poland_js/core/scanner.py`) — pojedyncze przejście po tekście. Skaner rozpoznaje łańcuchy znaków, komentarze, wyrażenia regularne, szablony z `${...}`, liczby, identyfikatory i operatory. Każdy token ma pozycję, wiersz i kolumnę. Wyrażenia regularne są rozpoznawane na podstawie poprzedzającego tokenu i właściciela nawiasu, co pozwala odróżnić `/` od początku wyrażenia regularnego.
2. **Strumień tokenów** (`poland_js/core/token_stream.py`) — tablice indeksów: poprzedni i następny token znaczący oraz pozycja w strumieniu tokenów znaczących. Dzięki temu pomijanie komentarzy i białych znaków jest stałe czasowo.
3. **Mapa nawiasów** (`poland_js/core/frames.py`) — parowanie nawiasów i klasyfikacja każdej pary klamrowej: klasa, obiekt, blok, `switch`. Dla każdego tokenu zapisywany jest otaczający kontekst klamrowy.
4. **Kontekst tłumaczenia** (`poland_js/core/context.py`) — zapytania o pozycję członka klasy/obiektu, klucz właściwości, nagłówek pętli `dla`, deklarację modułu oraz nazwy zmiennych zadeklarowanych jako kolekcje.
5. **Walidacja trybu ścisłego** (`poland_js/translation/strict.py`) — odrzuca angielskie słowa kluczowe użyte jako składnia, z komunikatem zawierającym wiersz i kolumnę.
6. **Tłumaczenie** (`poland_js/translation/*.py`) — identyfikatory są tłumaczone kontekstowo: członkowie po kropce, słowa kontekstowe (`z`, `w`, `domyślnie`, `konstruktor`, `pobierz`, `ustaw`, `statyczna`, `asynchronicznie`), słowa kluczowe i aliasy globali.

## Złożoność

Skanowanie, budowa strumienia i mapy nawiasów są liniowe względem liczby tokenów. Tłumaczenie identyfikatorów korzysta z tablic indeksów i zbiorów, więc również jest liniowe; jedynym dodatkowym przebiegiem jest jednorazowe zebranie nazw kolekcji (`find_collection_names`).

## Moduły

| Katalog | Zawartość |
|---|---|
| `poland_js/core/` | tokeny, skaner, strumień, nawiasy, kontekst, błędy |
| `poland_js/tables/` | dane: słowa kluczowe, aliasy globali i metod |
| `poland_js/translation/` | logika tłumaczenia i walidacja |
| `poland_js/cli/` | polecenia `kompiluj`, `uruchom`, `mapa` |

## Ograniczenia

Transpiler nie jest pełnym parserem ECMAScript. Nie obsługuje TypeScriptu, JSX ani eksperymentalnych rozszerzeń. Klasyfikacja nawiasów klamrowych opiera się na heurystykach (poprzedzający token, słowo `klasa`/`funkcja`), a nie na pełnej analizie składni.

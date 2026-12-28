import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from poland_js import PolandJSError, transpile
from poland_js.core.context import TokenContext
from poland_js.core.frames import build_frame_map
from poland_js.core.scanner import Scanner
from poland_js.core.token_stream import TokenStream


def _index_of(context: TokenContext, text: str) -> int:
    return next(index for index, token in enumerate(context.tokens) if token.text == text)


def _context(source: str) -> TokenContext:
    tokens = Scanner(source).scan()
    stream = TokenStream(tokens)
    return TokenContext(source, tokens, stream, build_frame_map(tokens, stream))


class ScannerTests(unittest.TestCase):
    def test_source_round_trip(self):
        source = (
            'stała tekst = "abc";\n'
            "// komentarz\n"
            "stała wzór = /[a-z]+/g;\n"
            "stała szablon = `x ${liczba} y`;\n"
        )
        tokens = Scanner(source).scan()
        self.assertEqual("".join(token.text for token in tokens), source)

    def test_line_and_column_tracking(self):
        tokens = [t for t in Scanner("a\n  b\n\nc").scan() if t.kind == "identifier"]
        self.assertEqual([(t.line, t.column) for t in tokens], [(1, 1), (2, 3), (4, 1)])

    def test_regex_after_control_parenthesis(self):
        source = "jeśli (prawda) /x/.test(a);"
        kinds = [t.kind for t in Scanner(source).scan() if t.kind not in {"ws", "comment"}]
        self.assertIn("regex", kinds)

    def test_division_is_not_regex(self):
        source = "stała a = b / c / d;"
        self.assertEqual(
            [t.kind for t in Scanner(source).scan() if t.kind == "regex"], []
        )

    def test_optional_chain_before_digit(self):
        source = "a?.5:1"
        tokens = [t.text for t in Scanner(source).scan() if t.kind not in {"ws"}]
        self.assertEqual(tokens, ["a", "?", ".5", ":", "1"])

    def test_template_expression_keeps_code_tokens(self):
        source = "`${jeśli (prawda) zwróć 1;}`"
        kinds = [t.kind for t in Scanner(source).scan()]
        self.assertIn("template_expr_start", kinds)
        self.assertIn("template_expr_end", kinds)
        self.assertEqual(
            transpile(source), "`${if (true) return 1;}`"
        )


class FrameTests(unittest.TestCase):
    def test_nested_switch_and_object(self):
        source = "wybierz (x) { przypadek 1: stała o = { a: 1 }; przerwij; }"
        context = _context(source)
        switch_case = next(
            index for index, token in enumerate(context.tokens) if token.text == "przypadek"
        )
        self.assertTrue(context.enclosing_switch(switch_case))
        inner_brace = next(
            index
            for index, token in enumerate(context.tokens)
            if token.kind == "punct" and token.text == "{" and index > switch_case
        )
        self.assertTrue(context.enclosing_object(inner_brace + 1))

    def test_class_body_detected_after_extends(self):
        source = "klasa A rozszerza B { konstruktor() {} }"
        context = _context(source)
        self.assertTrue(context.enclosing_class(_index_of(context, "konstruktor")))


class TranslationTests(unittest.TestCase):
    def test_collection_receiver_is_rewritten(self):
        source = "stała mapa = nowy Mapa(); mapa.ustaw('a', 1); mapa.pobierz('a');"
        expected = "const mapa = new Map(); mapa.set('a', 1); mapa.get('a');"
        self.assertEqual(transpile(source), expected)

    def test_object_property_named_like_alias_is_preserved(self):
        source = "stała o = { wartość: 1 }; konsola.wypisz(o.wartość);"
        expected = "const o = { wartość: 1 }; console.log(o.value);"
        self.assertEqual(transpile(source), expected)

    def test_accessor_declaration_is_not_translated(self):
        source = "klasa A { pobierz x() { zwróć 1; } ustaw x(v) { } }"
        expected = "class A { get x() { return 1; } set x(v) { } }"
        self.assertEqual(transpile(source), expected)

    def test_async_generator_keeps_keyword(self):
        source = "asynchronicznie funkcja* gen() { oddaj 1; }"
        expected = "async function* gen() { yield 1; }"
        self.assertEqual(transpile(source), expected)

    def test_unknown_identifier_is_preserved(self):
        source = "stała nazwa = 'x';"
        self.assertEqual(transpile(source), "const nazwa = 'x';")

    def test_empty_source_stays_empty(self):
        self.assertEqual(transpile(""), "")

    def test_unterminated_constructs_are_preserved(self):
        source = "niech x = \"niezamknięty"
        self.assertEqual(transpile(source, strict_polish=False), "let x = \"niezamknięty")

    def test_collection_alias_needs_declaration(self):
        self.assertEqual(transpile("lista.wartości();"), "lista.values();")
        self.assertEqual(
            transpile("stała mapa = nowy Mapa(); mapa.wartości();"),
            "const mapa = new Map(); mapa.values();",
        )

    def test_translation_error_reports_position(self):
        with self.assertRaises(PolandJSError) as raised:
            transpile("stała a = 1;\nzwróć if (a) 1;")
        self.assertIn("wierszu 2", str(raised.exception))


if __name__ == "__main__":
    unittest.main()

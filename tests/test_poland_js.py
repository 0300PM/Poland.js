import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from poland_js import PolandJSError, transpile


class TranspilerTests(unittest.TestCase):
    def test_keywords_and_logical_operators(self):
        source = "funkcja f(x) { jeśli (x oraz prawda) zwróć brak; inaczej zwróć fałsz; }"
        expected = "function f(x) { if (x && true) return null; else return false; }"
        self.assertEqual(transpile(source), expected)

    def test_strings_comments_and_template_expressions(self):
        source = '''// jeśli stała funkcja — komentarz
stała tekst = "jeśli stała"; /* zwróć */
stała szablon = `witaj, ${jeśli (prawda) zwróć "Ada";}`;'''
        expected = '''// jeśli stała funkcja — komentarz
const tekst = "jeśli stała"; /* zwróć */
const szablon = `witaj, ${if (true) return "Ada";}`;'''
        self.assertEqual(transpile(source), expected)

    def test_member_names_and_object_keys_are_not_keywords(self):
        source = 'stała obiekt = { jeśli: 1, funkcja() { zwróć 2; } }; obiekt?.jeśli();'
        expected = 'const obiekt = { jeśli: 1, funkcja() { return 2; } }; obiekt?.jeśli();'
        self.assertEqual(transpile(source), expected)

    def test_for_of_for_in_and_import(self):
        source = '''importuj { suma jako razem } z "./math.js";
forLoop:
  dla (niech element z elementy) { kontynuuj; }
dla (niech klucz w obiekt) { przerwij; }'''
        expected = '''import { suma as razem } from "./math.js";
forLoop:
  for (let element of elementy) { continue; }
for (let klucz in obiekt) { break; }'''
        self.assertEqual(transpile(source), expected)

    def test_default_export_and_switch(self):
        source = '''eksportuj domyślnie funkcja znajdźTekst(x) {
  wybierz (x) {
    przypadek 1: zwróć "jeden";
    domyślnie: zwróć "inny";
  }
}'''
        expected = '''export default function znajdźTekst(x) {
  switch (x) {
    case 1: return "jeden";
    default: return "inny";
  }
}'''
        self.assertEqual(transpile(source), expected)

    def test_class_constructor_and_polish_api_aliases(self):
        source = '''klasa Osoba {
  konstruktor(imie) { bieżący.imie = imie; }
}
konsola.wypisz(Matematyka.potęga(2, 3));'''
        expected = '''class Osoba {
  constructor(imie) { this.imie = imie; }
}
console.log(Math.pow(2, 3));'''
        self.assertEqual(transpile(source), expected)

    def test_common_member_aliases(self):
        self.assertEqual(
            transpile('lista.dodaj(2); lista.mapuj(x => x * 2); tekst.długość;'),
            'lista.push(2); lista.map(x => x * 2); tekst.length;',
        )

    def test_regex_is_not_translated(self):
        source = 'stała wzorzec = /jeśli|stała|}/u;'
        self.assertEqual(transpile(source), 'const wzorzec = /jeśli|stała|}/u;')

    def test_english_syntax_is_rejected_by_default(self):
        with self.assertRaisesRegex(PolandJSError, "użyj polskiego odpowiednika 'jeśli'"):
            transpile('if (prawda) { zwróć 1; }')
        self.assertEqual(
            transpile('if (true) { return 1; }', strict_polish=False),
            'if (true) { return 1; }',
        )

    def test_raw_english_property_names_are_preserved(self):
        self.assertEqual(
            transpile('stała obiekt = { if: 1 }; obiekt.if;'),
            'const obiekt = { if: 1 }; obiekt.if;',
        )

    def test_raw_default_and_constructor_syntax_is_rejected(self):
        with self.assertRaisesRegex(PolandJSError, "'domyślnie'"):
            transpile('wybierz (x) { default: przerwij; }')
        with self.assertRaisesRegex(PolandJSError, "'konstruktor'"):
            transpile('klasa A { constructor() {} }')

    def test_for_loop_statement_inside_function_is_translated(self):
        source = 'funkcja f() {\n  dla (niech i = 0; i < 3; i++) {\n    konsola.wypisz(i);\n  }\n}'
        expected = 'function f() {\n  for (let i = 0; i < 3; i++) {\n    console.log(i);\n  }\n}'
        self.assertEqual(transpile(source), expected)

    def test_for_loop_statement_after_previous_statement(self):
        source = 'stała a = 1;\ndla (niech i = 0; i < 2; i++) { przerwij; }'
        expected = 'const a = 1;\nfor (let i = 0; i < 2; i++) { break; }'
        self.assertEqual(transpile(source), expected)

    def test_statement_inside_plain_block_is_translated(self):
        source = '{ jeśli (prawda) zwróć 1; }'
        expected = '{ if (true) return 1; }'
        self.assertEqual(transpile(source), expected)

    def test_object_members_are_preserved(self):
        source = 'stała o = {\n  jeśli: 1,\n  funkcja() { zwróć 2; },\n};'
        expected = 'const o = {\n  jeśli: 1,\n  funkcja() { return 2; },\n};'
        self.assertEqual(transpile(source), expected)

    def test_accessors_and_static_members(self):
        source = '''klasa A {
  statyczna wartość = 1;
  pobierz x() { zwróć bieżący.wartość; }
  ustaw x(v) { bieżący.wartosc = v; }
}'''
        expected = '''class A {
  static wartość = 1;
  get x() { return this.value; }
  set x(v) { this.wartosc = v; }
}'''
        self.assertEqual(transpile(source), expected)


if __name__ == "__main__":
    unittest.main()

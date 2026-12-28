from __future__ import annotations

import argparse
import sys
from typing import Sequence

from poland_js.cli.node_runner import run_in_node
from poland_js.cli.source_io import read_source, write_output
from poland_js.cli.syntax_map import format_syntax_map
from poland_js.core.errors import PolandJSError
from poland_js.translation.pipeline import transpile

DESCRIPTION = "Transpiler polskiej składni JavaScriptu do standardowego JavaScriptu."


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    if args.command == "mapa":
        print(format_syntax_map())
        return 0
    try:
        return _run_command(args)
    except (OSError, PolandJSError) as error:
        print(f"Poland.js: {error}", file=sys.stderr)
        return 1


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="poland-js", description=DESCRIPTION)
    subparsers = parser.add_subparsers(dest="command")
    _add_compile_parser(subparsers)
    _add_run_parser(subparsers)
    subparsers.add_parser("mapa", help="pokaż skróconą mapę słów kluczowych")
    return parser


def _add_strict_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--luźno",
        action="store_true",
        help="pozwól na angielskie słowa kluczowe JS",
    )


def _add_compile_parser(subparsers: argparse._SubParsersAction) -> None:
    compile_parser = subparsers.add_parser("kompiluj", help="przetłumacz plik .pjs na JavaScript")
    compile_parser.add_argument("źródło", help="plik wejściowy .pjs albo - dla stdin")
    compile_parser.add_argument(
        "-o",
        "--wyjście",
        dest="output",
        help="plik wynikowy; bez opcji wynik trafia na stdout",
    )
    _add_strict_option(compile_parser)


def _add_run_parser(subparsers: argparse._SubParsersAction) -> None:
    run_parser = subparsers.add_parser("uruchom", help="przetłumacz i uruchom plik przez Node.js")
    run_parser.add_argument("źródło", help="plik wejściowy .pjs")
    run_parser.add_argument(
        "argumenty",
        nargs=argparse.REMAINDER,
        help="argumenty przekazywane programowi po --",
    )
    _add_strict_option(run_parser)


def _run_command(args: argparse.Namespace) -> int:
    source, source_path = read_source(args.źródło)
    strict_polish = not getattr(args, "luźno", False)
    if args.command == "kompiluj":
        write_output(transpile(source, strict_polish=strict_polish), args.output)
        return 0
    program_arguments = list(args.argumenty)
    if program_arguments and program_arguments[0] == "--":
        program_arguments.pop(0)
    return run_in_node(source, source_path, program_arguments, strict_polish=strict_polish)

from __future__ import annotations

import sys
from pathlib import Path


def read_source(path: str) -> tuple[str, Path | None]:
    if path == "-":
        return sys.stdin.read(), None
    source_path = Path(path).resolve()
    return source_path.read_text(encoding="utf-8"), source_path


def write_output(text: str, destination: str | None) -> None:
    if destination:
        Path(destination).write_text(text, encoding="utf-8")
        return
    sys.stdout.write(text)

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Sequence

from poland_js.translation.pipeline import transpile

NODE_NOT_FOUND_MESSAGE = (
    "Nie znaleziono Node.js. Zainstaluj Node.js albo użyj polecenia `kompiluj`."
)


def run_in_node(
    source: str,
    source_path: Path | None,
    arguments: Sequence[str],
    *,
    strict_polish: bool = True,
) -> int:
    node = shutil.which("node")
    if node is None:
        print(NODE_NOT_FOUND_MESSAGE, file=sys.stderr)
        return 2
    directory = source_path.parent if source_path else Path.cwd()
    code = transpile(source, strict_polish=strict_polish)
    script_path = _write_temporary_script(code, directory)
    try:
        completed = subprocess.run(
            [node, str(script_path), *arguments],
            cwd=directory,
            check=False,
        )
        return completed.returncode
    finally:
        _remove_temporary_script(script_path)


def _write_temporary_script(code: str, directory: Path) -> Path:
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".mjs",
        prefix=".poland-js-",
        dir=directory,
        encoding="utf-8",
        delete=False,
    ) as handle:
        handle.write(code)
        return Path(handle.name)


def _remove_temporary_script(path: Path) -> None:
    try:
        path.unlink()
    except OSError:
        pass

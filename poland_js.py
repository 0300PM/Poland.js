from __future__ import annotations

from poland_js.cli.main import main
from poland_js.core.errors import PolandJSError
from poland_js.translation.pipeline import transpile

__all__ = ["PolandJSError", "main", "transpile"]

if __name__ == "__main__":
    raise SystemExit(main())

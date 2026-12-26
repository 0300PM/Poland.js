from __future__ import annotations


class PolandJSError(ValueError):
    pass


class PolandJSSyntaxError(PolandJSError):
    pass


class PolandJSTranslationError(PolandJSError):
    pass

"""Simple internationalization helpers.

API:
- load_language(lang) -> dict
- translate(key, lang, default=None)
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path


@lru_cache
def load_language(lang: str) -> dict[str, str]:
    path = Path(__file__).resolve().parent.parent / "i18n" / f"{lang}.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def translate(key: str, lang: str = "en", default: str | None = None) -> str:
    """Translate ``key`` into the given ``lang``.

    Returns ``default`` if provided and key is missing; otherwise returns key.
    """
    table = load_language(lang)
    if key in table:
        return table[key]
    return default if default is not None else key

"""Simple internationalization helpers."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path


@lru_cache
def _load(lang: str) -> dict[str, str]:
    path = Path(__file__).resolve().parent.parent / "i18n" / f"{lang}.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def translate(key: str, lang: str = "en") -> str:
    """Translate ``key`` into the given ``lang``."""
    return _load(lang).get(key, key)

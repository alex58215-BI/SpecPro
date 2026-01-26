"""Very small text splitter used for stubs."""

from __future__ import annotations

from typing import List


def split_text(text: str, delimiter: str = "\n\n") -> List[str]:
    """Split ``text`` into chunks."""
    return [chunk.strip() for chunk in text.split(delimiter) if chunk.strip()]

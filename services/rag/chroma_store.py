"""Simplified in-memory store emulating ChromaDB."""

from __future__ import annotations

from typing import List

from .base import RAGStore


class ChromaStore(RAGStore):
    def __init__(self) -> None:
        self._docs: List[str] = []

    def add_documents(self, docs: List[str]) -> None:
        self._docs.extend(docs)

    def query(self, query: str) -> List[str]:  # pragma: no cover - trivial
        return list(self._docs)

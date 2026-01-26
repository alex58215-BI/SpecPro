"""Simple pipeline combining splitter and store."""

from __future__ import annotations

from typing import List

from .base import RAGStore
from .splitter import split_text


class RAGPipeline:
    def __init__(self, store: RAGStore) -> None:
        self.store = store

    def ingest(self, text: str) -> None:
        self.store.add_documents(split_text(text))

    def retrieve(self, query: str) -> List[str]:
        return self.store.query(query)

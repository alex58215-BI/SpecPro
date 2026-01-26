"""Abstract interface for retrieval augmented generation stores.

Pluggable contract used by the app and pipelines. Implementations should
support persistence and basic statistics, and return structured results
with text and source metadata.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Union, TypedDict


class RetrievedChunk(TypedDict):
    text: str
    source: str


class RAGStore(ABC):
    @abstractmethod
    def ingest(self, docs: List[Union[Path, bytes]], metadata: Dict) -> None:
        """Ingest one or more documents with shared ``metadata``.

        Implementations may perform loading, splitting, embedding and storage.
        """

    @abstractmethod
    def query(self, question: str, top_k: int = 5) -> List[RetrievedChunk]:
        """Return top-k relevant chunks with basic source metadata."""

    @abstractmethod
    def stats(self) -> Dict:
        """Return store statistics (e.g., counts, distinct sources)."""

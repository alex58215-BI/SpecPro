"""Abstract interface for retrieval augmented generation stores."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List


class RAGStore(ABC):
    @abstractmethod
    def add_documents(self, docs: List[str]) -> None:
        """Add documents to the store."""

    @abstractmethod
    def query(self, query: str) -> List[str]:
        """Return documents relevant to ``query``."""

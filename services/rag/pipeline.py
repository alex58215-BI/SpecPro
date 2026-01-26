"""RAG pipeline: load -> split -> embed -> add to store."""

from __future__ import annotations

from typing import Dict, List, Union
from pathlib import Path

from .base import RAGStore, RetrievedChunk
from .splitter import load_pdf_or_text, chunk_text


class RAGPipeline:
    def __init__(self, store: RAGStore) -> None:
        self.store = store

    def ingest(self, docs: List[Union[Path, bytes]], metadata: Dict) -> Dict:
        """Ingest documents via the store and return a summary.

        Counts are estimated locally for UI feedback.
        """
        counts = {"documents": 0, "chunks": 0}
        for item in docs:
            text, _ = load_pdf_or_text(item)
            if not text:
                continue
            counts["documents"] += 1
            counts["chunks"] += len(chunk_text(text))
        # Delegate ingestion to the store
        self.store.ingest(docs, metadata)
        return counts

    def answer_prompt(self, template_section_title: str, product_id: str, language: str, top_k: int = 5) -> List[RetrievedChunk]:
        question = f"[{language}] {template_section_title} (product_id:{product_id})"
        return self.store.query(question, top_k=top_k)

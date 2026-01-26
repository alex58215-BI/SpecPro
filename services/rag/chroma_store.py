"""Chroma-backed RAG store with offline-friendly fallback.

Behavior:
- Uses Chromadb persistent client at ./.chroma if available
- Falls back to in-memory vectors + cosine similarity if chroma import fails
- Stores source and common metadata (product_group, product_id)
"""

from __future__ import annotations

from typing import Dict, List, Tuple, Union
from pathlib import Path
import math

from .base import RAGStore, RetrievedChunk
from .splitter import load_pdf_or_text, chunk_text
from services.llm.base import LLMProvider


class _EmbeddingAdapter:
    def __init__(self, provider: LLMProvider) -> None:
        self.provider = provider

    def __call__(self, texts: List[str]) -> List[List[float]]:  # chroma 0.4 style
        return self.provider.embed(texts)

    # Some chroma versions expect embed_query/documents
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self.provider.embed(texts)

    def embed_query(self, text: str) -> List[float]:
        return self.provider.embed([text])[0]


class ChromaStore(RAGStore):
    def __init__(
        self,
        embedding_provider: LLMProvider,
        collection_name: str = "specpro",
        persist_dir: str = ".chroma",
    ) -> None:
        self._provider = embedding_provider
        self._persist_dir = persist_dir
        self._mem_texts: List[str] = []
        self._mem_meta: List[Dict] = []
        self._use_chroma = False
        try:
            import chromadb  # type: ignore

            self._client = chromadb.PersistentClient(path=persist_dir)
            self._collection = self._client.get_or_create_collection(
                name=collection_name,
                embedding_function=_EmbeddingAdapter(embedding_provider),
            )
            self._use_chroma = True
        except Exception:  # pragma: no cover - environment dependent
            self._client = None
            self._collection = None

    def _add_texts(self, texts: List[str], metadatas: List[Dict]) -> None:
        if self._use_chroma:
            ids = [f"doc-{i}-{len(texts[i])}-{hash(texts[i]) & 0xFFFF}" for i in range(len(texts))]
            self._collection.add(documents=texts, metadatas=metadatas, ids=ids)
        else:
            self._mem_texts.extend(texts)
            self._mem_meta.extend(metadatas)

    def ingest(self, docs: List[Union[Path, bytes]], metadata: Dict) -> None:
        texts: List[str] = []
        metas: List[Dict] = []
        for item in docs:
            text, source = load_pdf_or_text(item)
            if not text:
                continue
            chunks = chunk_text(text)
            for ch in chunks:
                texts.append(ch)
                m = {"source": source}
                m.update(metadata)
                metas.append(m)
        if texts:
            self._add_texts(texts, metas)

    def query(self, question: str, top_k: int = 5) -> List[RetrievedChunk]:
        if self._use_chroma:
            res = self._collection.query(query_texts=[question], n_results=top_k)
            docs = res.get("documents", [[]])[0]
            metas = res.get("metadatas", [[]])[0]
            out: List[RetrievedChunk] = []
            for d, m in zip(docs, metas):
                out.append({"text": d, "source": str(m.get("source", ""))})
            return out
        # Fallback: cosine over in-memory vectors
        if not self._mem_texts:
            return []
        qv = self._provider.embed([question])[0]
        evs = self._provider.embed(self._mem_texts)
        scored: List[Tuple[float, int]] = []
        for i, v in enumerate(evs):
            # cosine since vectors are normalized in provider
            score = sum(a * b for a, b in zip(qv, v))
            scored.append((score, i))
        scored.sort(reverse=True)
        out: List[RetrievedChunk] = []
        for _, i in scored[:top_k]:
            out.append({"text": self._mem_texts[i], "source": str(self._mem_meta[i].get("source", ""))})
        return out

    def stats(self) -> Dict:
        if self._use_chroma:
            try:
                count = self._collection.count()  # type: ignore[attr-defined]
            except Exception:
                count = None
            return {"backend": "chroma", "persist_dir": self._persist_dir, "count": count}
        return {"backend": "memory", "count": len(self._mem_texts)}

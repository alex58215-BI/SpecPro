"""Abstract LLM provider.

Contract:
- generate(system_prompt, user_prompt, temperature, seed) -> str
- embed(texts) -> list[list[float]]

Implementations should be deterministic for identical inputs when a seed is
provided. `embed` enables RAG stores without coupling to vendor SDKs.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional


class LLMProvider(ABC):
    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.0,
        seed: Optional[int] = None,
    ) -> str:
        """Return model output for the composed prompts."""

    @abstractmethod
    def embed(self, texts: List[str]) -> List[List[float]]:
        """Return embeddings for ``texts`` in model-native space."""

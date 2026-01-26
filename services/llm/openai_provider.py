"""Placeholder OpenAI provider implementation."""

from __future__ import annotations

from .base import LLMProvider


class OpenAIProvider(LLMProvider):
    def __init__(self, model: str = "gpt-4") -> None:
        self.model = model

    def generate(self, prompt: str) -> str:  # pragma: no cover - simple stub
        return f"{self.model}:{prompt}"

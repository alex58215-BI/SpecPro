"""OpenAI provider implementation (offline-friendly).

Behavior:
- Reads `OPENAI_API_KEY` and `OPENAI_MODEL` from environment if available.
- If the OpenAI SDK is importable and an API key is present, uses the Chat
  Completions API with optional `seed` when supported by the SDK.
- Otherwise, falls back to a deterministic stub that combines prompts.

Also provides a deterministic hashing-based `embed()` for local dev/tests.
"""

from __future__ import annotations

from .base import LLMProvider
from typing import List, Optional
import math
import hashlib
import os


class OpenAIProvider(LLMProvider):
    def __init__(self, model: Optional[str] = None) -> None:
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.api_key = os.getenv("OPENAI_API_KEY")

        # Lazy client init to avoid import errors in offline envs
        self._client = None

    def _ensure_client(self) -> None:
        if self._client is not None:
            return
        if not self.api_key:
            return
        try:
            # OpenAI SDK v1 style
            from openai import OpenAI  # type: ignore

            self._client = OpenAI(api_key=self.api_key)
        except Exception:
            self._client = None

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.0,
        seed: Optional[int] = None,
    ) -> str:  # pragma: no cover - environment dependent
        self._ensure_client()
        if self._client is not None and self.api_key:
            try:
                kwargs = {
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": max(0.0, min(2.0, float(temperature))),
                }
                # Newer SDK supports seed in responses API
                if seed is not None:
                    kwargs["seed"] = int(seed)
                resp = self._client.chat.completions.create(**kwargs)
                content = resp.choices[0].message.content if resp.choices else ""
                return content or ""
            except Exception:
                # fall back to stub below
                pass
        # Deterministic offline stub
        # Combine hashes of inputs and return a short, repeatable synthesis
        seed_val = 0 if seed is None else seed
        h = hashlib.sha256(
            f"{self.model}|{temperature}|{seed_val}|{system_prompt}|{user_prompt}".encode(
                "utf-8"
            )
        ).hexdigest()
        return f"[stub:{self.model}:{seed_val}]\n{user_prompt}\n# {h[:16]}"

    def embed(self, texts: List[str]) -> List[List[float]]:
        # Hashing trick: map tokens to a fixed-size vector via modular buckets
        dim = 256
        out: List[List[float]] = []
        for text in texts:
            vec = [0.0] * dim
            # Simple tokenization on whitespace
            for tok in text.split():
                h = int(hashlib.sha256(tok.encode("utf-8")).hexdigest(), 16)
                idx = h % dim
                vec[idx] += 1.0
            # L2 normalize for cosine similarity
            norm = math.sqrt(sum(v * v for v in vec)) or 1.0
            out.append([v / norm for v in vec])
        return out

"""Base renderer interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

from core.models import GenerationResult


class BaseRenderer(ABC):
    @abstractmethod
    def render(self, result: GenerationResult) -> str:
        """Render ``result`` into a string."""

"""Base renderer interface.

Renderers output Markdown for now. DOCX/PDF exporters can be added behind
the same interface in the future.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from core.models import GenerationResult, SpecDocument


class BaseRenderer(ABC):
    @abstractmethod
    def to_markdown(self, spec: SpecDocument) -> str:
        """Render a spec document as Markdown."""

    # Back-compat convenience used by tests and existing code
    def render(self, result: GenerationResult) -> str:  # pragma: no cover
        return self.to_markdown(result.document)

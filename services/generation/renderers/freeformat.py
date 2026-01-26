"""Free-format renderer producing Markdown."""

from __future__ import annotations

from core.models import GenerationResult, SpecDocument

from .base import BaseRenderer


class FreeFormatRenderer(BaseRenderer):
    def to_markdown(self, spec: SpecDocument) -> str:
        lines = []
        for sec in spec.sections:
            content = sec.content.strip()
            lines.append(f"# {sec.title}\n\n{content}")
        return "\n\n".join(lines).strip() + "\n"

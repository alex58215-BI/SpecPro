"""MasterSpec-style renderer.

Headings are numbered sequentially as level-2 Markdown headings to avoid
ordered-list rendering. Output is Markdown.
"""

from __future__ import annotations

from core.models import GenerationResult, SpecDocument

from .base import BaseRenderer


class MasterSpecRenderer(BaseRenderer):
    def to_markdown(self, spec: SpecDocument) -> str:
        lines = []
        for idx, sec in enumerate(spec.sections, 1):
            title = f"## {idx}. {sec.title}"
            content = sec.content.strip()
            lines.append(f"{title}\n\n{content}")
        return "\n\n".join(lines).strip() + "\n"

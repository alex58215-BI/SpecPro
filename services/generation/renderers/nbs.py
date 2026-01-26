"""NBS-style renderer.

NBS favors short clauses and clear headings. Output is Markdown.
"""

from __future__ import annotations

from core.models import GenerationResult, SpecDocument

from .base import BaseRenderer


class NBSRenderer(BaseRenderer):
    def to_markdown(self, spec: SpecDocument) -> str:
        lines = []
        for sec in spec.sections:
            title = f"## {sec.title}"
            content = "\n".join(x.strip() for x in sec.content.strip().splitlines())
            # Encourage short clauses by splitting long paragraphs into bullets
            if len(content) > 600:
                bullets = [p.strip() for p in content.split(". ") if p.strip()]
                content = "\n".join(f"- {b.strip('.')}" for b in bullets)
            lines.append(f"{title}\n\n{content}")
        return "\n\n".join(lines).strip() + "\n"

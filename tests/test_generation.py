from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

from core.models import GenerationRequest, SpecDocument, SpecSection
from services.generation.generator import generate_spec


class DummyProvider:
    def __init__(self) -> None:
        self.model = "dummy"

    def generate(
        self, system_prompt: str, user_prompt: str, temperature: float = 0.0, seed: Optional[int] = None
    ) -> str:
        # Deterministic response: echo a fixed sentence containing a hash-like suffix
        key = f"{temperature}|{seed}|{len(system_prompt)}|{len(user_prompt)}"
        return f"Section content ({key})\n\nSources:\n- source.pdf"

    def embed(self, texts: List[str]) -> List[List[float]]:
        # 2-dim simple embedding for tests
        return [[float(len(t) % 7), float(len(t) % 5)] for t in texts]


def test_generate_spec_preserves_section_ids(monkeypatch) -> None:
    # Patch OpenAIProvider used in generate_spec to our dummy
    monkeypatch.setattr(
        "services.generation.generator.OpenAIProvider", lambda *a, **k: DummyProvider()
    )

    req = GenerationRequest(
        product_id="P-123",
        product_group="altivar_process",
        format="masterspec",
        language="en",
        strict_template=True,
        rag_top_k=3,
        temperature=0.0,
        seed=42,
    )
    result = generate_spec(req)

    # Validate SpecDocument shape and ordering
    assert isinstance(result.document, SpecDocument)
    assert all(isinstance(s, SpecSection) for s in result.document.sections)
    assert len(result.document.sections) >= 8
    ids = [s.id for s in result.document.sections]
    # Compare to template ids from golden
    tmpl = json.loads(Path("data/templates/golden/masterspec/altivar_process.json").read_text())
    tmpl_ids = [s["id"] for s in tmpl["sections"]]
    assert ids == tmpl_ids

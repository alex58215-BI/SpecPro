from __future__ import annotations

import json
from pathlib import Path

from core.models import SpecTemplate


def test_templates_load() -> None:
    template_dir = Path("data/templates/product_groups")
    for path in template_dir.glob("*.json"):
        data = json.loads(path.read_text())
        tmpl = SpecTemplate.model_validate(data)
        assert tmpl.product_group
        assert tmpl.sections

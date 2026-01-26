from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from core.models import SpecTemplate


def _validate_against_schema(instance: Dict, schema: Dict) -> None:
    # Required properties
    for key in schema.get("required", []):
        assert key in instance, f"missing required key: {key}"
    # product_group const
    const_pg = schema.get("properties", {}).get("product_group", {}).get("const")
    if const_pg is not None:
        assert instance.get("product_group") == const_pg
    # enums
    for k in ("format", "language"):
        allowed = schema.get("properties", {}).get(k, {}).get("enum")
        if allowed:
            assert instance.get(k) in allowed
    # metadata
    md_req = schema.get("properties", {}).get("metadata", {}).get("required", [])
    if md_req:
        md = instance.get("metadata", {})
        for m in md_req:
            assert m in md
    # sections
    assert isinstance(instance.get("sections"), list)
    min_items = schema.get("properties", {}).get("sections", {}).get("minItems", 0)
    assert len(instance["sections"]) >= min_items
    # recursive sections keys
    def _check_section(sec: Dict) -> None:
        for key in ("id", "title", "content", "subsections"):
            assert key in sec
        for sub in sec.get("subsections", []) or []:
            _check_section(sub)

    for s in instance["sections"]:
        _check_section(s)


def test_golden_templates_validate_against_schemas() -> None:
    groups = ["altivar_process", "eae"]
    for fmt in ["masterspec", "nbs"]:
        folder = Path("data/templates/golden") / fmt
        for path in folder.glob("*.json"):
            data = json.loads(path.read_text())
            # Pydantic strict validation
            tmpl = SpecTemplate.model_validate(data)
            assert tmpl.product_group in groups
            # Schema validation
            schema_path = Path("data/templates/product_groups") / f"{tmpl.product_group}.json"
            schema = json.loads(schema_path.read_text())
            _validate_against_schema(data, schema)

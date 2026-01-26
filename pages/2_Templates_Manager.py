import json
from pathlib import Path
from typing import Dict

import streamlit as st


TEMPLATES_ROOT = Path("data/templates")


def _validate_against_group_schema(data: Dict) -> tuple[bool, str]:
    try:
        group = data.get("product_group")
        if not group:
            return False, "Missing product_group"
        schema_path = TEMPLATES_ROOT / "product_groups" / f"{group}.json"
        if not schema_path.exists():
            return False, f"Schema not found for group '{group}'"
        schema = json.loads(schema_path.read_text())
        # Minimal checks
        for key in schema.get("required", []):
            if key not in data:
                return False, f"Missing required key: {key}"
        const_pg = schema.get("properties", {}).get("product_group", {}).get("const")
        if const_pg and data.get("product_group") != const_pg:
            return False, f"product_group must be '{const_pg}'"
        # sections length
        min_items = schema.get("properties", {}).get("sections", {}).get("minItems", 0)
        if not isinstance(data.get("sections"), list) or len(data["sections"]) < min_items:
            return False, f"At least {min_items} sections required"
        return True, "OK"
    except Exception as e:
        return False, f"Validation error: {e}"


st.title("Templates Manager")
st.caption("List, upload, and validate spec templates.")

# List current golden templates
st.subheader("Current Templates")
cols = st.columns(3)
for i, fmt in enumerate(["masterspec", "nbs"]):
    with cols[i]:
        st.markdown(f"**{fmt}**")
        folder = TEMPLATES_ROOT / "golden" / fmt
        for p in sorted(folder.glob("*.json")):
            st.write(p.name)

st.divider()

st.subheader("Upload New Template")
uploaded = st.file_uploader("JSON template", type=["json"])
version_note = st.text_input("Version note (optional)")

if uploaded is not None:
    try:
        data = json.loads(uploaded.getvalue().decode("utf-8"))
    except Exception as e:
        st.error(f"Invalid JSON: {e}")
        st.stop()

    ok, msg = _validate_against_group_schema(data)
    if ok:
        group = data.get("product_group")
        fmt = data.get("format", "freeformat")
        lang = data.get("language", "en")
        suffix = ".es" if lang == "es" else ""
        out_path = TEMPLATES_ROOT / "golden" / fmt / f"{group}{suffix}.json"
        out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        st.success(f"Saved template to {out_path}")
        if version_note:
            st.info(f"Version note: {version_note}")
    else:
        st.error(f"Validation failed: {msg}")

import json
from io import StringIO
from pathlib import Path

import streamlit as st

from core.models import GenerationRequest
from core.i18n import translate
from services.generation.generator import generate_spec
from services.generation.renderers.freeformat import FreeFormatRenderer
from services.generation.renderers.masterspec import MasterSpecRenderer
from services.generation.renderers.nbs import NBSRenderer


lang = st.session_state.get("lang", "en")

st.title(translate("ui.generate.title", lang))
st.write("Select product, format and language to generate a specification.")

# 1) Select product, format, language
product_display = st.selectbox(
    translate("ui.generate.select_group", lang),
    ["Altivar Process 6xx", "Altivar Process 9xx", "EAE"],
    index=["Altivar Process 6xx", "Altivar Process 9xx", "EAE"].index(
        st.session_state.get("sidebar_product", "Altivar Process 6xx")
    ),
)
fmt = st.selectbox(
    translate("ui.generate.select_format", lang),
    ["masterspec", "nbs", "freeformat"],
    index=["masterspec", "nbs", "freeformat"].index(
        st.session_state.get("sidebar_format", "masterspec")
    ),
)
_ = st.selectbox(
    translate("ui.generate.select_language", lang),
    ["en", "es"],
    index=["en", "es"].index(lang),
    key="lang",
)
product_id = st.text_input(translate("ui.generate.product_id", lang), value="")

col1, col2, col3 = st.columns(3)
with col1:
    strict_template = st.checkbox("Strict template", value=True)
    rag_top_k = st.slider(
        translate("ui.generate.rag_top_k", lang),
        1,
        10,
        int(st.session_state.get("rag_top_k_default", 5)),
    )
with col2:
    temperature = st.slider(
        translate("ui.generate.temperature", lang),
        0.0,
        1.0,
        float(st.session_state.get("temperature_default", 0.1)),
        0.1,
    )
with col3:
    seed = st.number_input(
        translate("ui.generate.seed", lang),
        value=int(st.session_state.get("seed_default", 0)),
        step=1,
    )

if st.button(translate("ui.generate.button", lang)):
    with st.spinner("Generating specification..."):
        # Map product selection to group
        if product_display.startswith("Altivar"):
            product_group = "altivar_process"
        else:
            product_group = "eae"
        # Build request
        req = GenerationRequest(
            product_id=product_id,
            product_group=product_group,  # informs template selection
            format=fmt,
            language=lang,
            strict_template=strict_template,
            rag_top_k=rag_top_k,
            temperature=temperature,
            seed=int(seed) if seed else None,
        )
        try:
            result = generate_spec(req)
        except Exception as e:
            st.error(f"Generation failed: {e}")
            st.stop()

    st.success("Generation complete.")
    # Warning banner when generation had no RAG context for sections
    warnings = (result.document.generation_notes or {}).get("warnings", [])
    if warnings:
        st.warning("RAG returned no context for some sections; generated from golden guidance only.")

    # Choose renderer
    if fmt == "masterspec":
        renderer = MasterSpecRenderer()
    elif fmt == "nbs":
        renderer = NBSRenderer()
    else:
        renderer = FreeFormatRenderer()

    md = renderer.to_markdown(result.document)
    preview_tab, json_tab, sources_tab = st.tabs(["Preview", "JSON", "Sources"])
    with preview_tab:
        st.markdown(md)
    with json_tab:
        st.json(result.document.model_dump())
    with sources_tab:
        if result.document.sources:
            for s in result.document.sources:
                st.write(f"- {s}")
        else:
            st.write("No sources.")

    # Downloads
    st.download_button(
        label="Download Markdown (.md)",
        data=md.encode("utf-8"),
        file_name=f"spec_{product_id or product_group}_{fmt}_{lang}.md",
        mime="text/markdown",
    )
    st.download_button(
        label="Download JSON",
        data=json.dumps(result.document.model_dump(), ensure_ascii=False, indent=2),
        file_name=f"spec_{product_id or product_group}_{fmt}_{lang}.json",
        mime="application/json",
    )

    st.caption("DOCX/PDF exports: TODO")

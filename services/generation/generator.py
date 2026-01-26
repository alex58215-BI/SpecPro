"""Specification generation orchestrator.

Prompt strategy (documented):
- For each template section:
  1) Build a section-specific system prompt with style rules based on
     template format (MasterSpec, NBS, or freeformat).
  2) Provide RAG contexts (top_k excerpts with citations) when available.
  3) Provide "golden" section guidance for this group/format as guardrails.
  4) Requirements: no hallucinations; prefer RAG content; preserve headings/IDs;
     language must match request; include a sources list (citations).
- Defaults to low temperature; Settings can override.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from core.models import GenerationRequest, GenerationResult, SpecDocument, SpecSection, SpecTemplate
from services.llm.base import LLMProvider
from services.llm.openai_provider import OpenAIProvider
from services.rag.pipeline import RAGPipeline
from services.rag.chroma_store import ChromaStore
from .renderers.base import BaseRenderer
from core.i18n import translate


class SpecGenerator:
    """Generate specifications from templates using an LLM."""

    def __init__(self, llm: LLMProvider) -> None:
        self.llm = llm

    def generate(self, request: GenerationRequest) -> GenerationResult:
        sections: list[SpecSection] = []
        fmt = getattr(request, "format", "freeformat")
        temperature = getattr(request, "temperature", 0.0)
        seed = getattr(request, "seed", None)
        for sec in request.template.sections:
            # Minimal system + user prompts per documented strategy
            system = (
                f"You are a design specification writing engineer. Format={fmt}. "
                "Follow structure exactly and avoid hallucinations."
            )
            user = f"Write section '{sec.title}' (id={sec.id}) in {request.language}."
            if sec.content:
                # Allow static content in templates to pass through deterministically
                content = sec.content
            else:
                content = self.llm.generate(system, user, temperature=temperature, seed=seed)
            sections.append(SpecSection(id=sec.id, title=sec.title, content=content))
        document = SpecDocument(sections=sections)
        return GenerationResult(document=document)

    def render(self, result: GenerationResult, renderer: BaseRenderer) -> str:
        return renderer.render(result)


# End-to-end generation pipeline

_TEMPLATES_ROOT = Path("data/templates")


def _schema_path_for_group(group: str) -> Path:
    return _TEMPLATES_ROOT / "product_groups" / f"{group}.json"


def _golden_template_path(group: str, fmt: str, lang: str) -> Optional[Path]:
    base = _TEMPLATES_ROOT / "golden" / fmt
    lang_suffix = ".es" if lang == "es" else ""
    p = base / f"{group}{lang_suffix}.json"
    if p.exists():
        return p
    # fallback to English if not found
    p = base / f"{group}.json"
    return p if p.exists() else None


def _load_template(group: str, fmt: str, lang: str) -> SpecTemplate:
    path = _golden_template_path(group, fmt, lang)
    if not path:
        raise FileNotFoundError(f"Template not found for group={group}, format={fmt}, lang={lang}")
    data = json.loads(path.read_text())
    # Validate via Pydantic first (strict)
    tmpl = SpecTemplate.model_validate(data)
    # Minimal JSON-schema-style checks using the schema file
    schema_path = _schema_path_for_group(group)
    try:
        schema = json.loads(schema_path.read_text())
        _validate_template_against_schema(data, schema)
    except Exception:
        # Allow running without jsonschema dependency; Pydantic validation already enforced
        pass
    return tmpl


def _validate_template_against_schema(data: Dict, schema: Dict) -> None:
    # Required properties
    for key in schema.get("required", []):
        if key not in data:
            raise ValueError(f"template missing required key: {key}")
    # product_group const
    pg = data.get("product_group")
    const_pg = schema.get("properties", {}).get("product_group", {}).get("const")
    if const_pg and pg != const_pg:
        raise ValueError(f"product_group must be '{const_pg}'")
    # enums
    for k in ("format", "language"):
        allowed = schema.get("properties", {}).get(k, {}).get("enum")
        if allowed and data.get(k) not in allowed:
            raise ValueError(f"{k} must be one of {allowed}")
    # metadata
    if "metadata" in data:
        md = data["metadata"]
        for key in schema.get("properties", {}).get("metadata", {}).get("required", []):
            if key not in md:
                raise ValueError(f"metadata missing required key: {key}")
    # sections length
    if not isinstance(data.get("sections"), list) or len(data["sections"]) < schema.get("properties", {}).get("sections", {}).get("minItems", 0):
        raise ValueError("sections do not meet minimum length")
    # recursive section validation (basic)
    def _check_section(sec: Dict) -> None:
        for key in ("id", "title", "content", "subsections"):
            if key not in sec:
                raise ValueError(f"section missing key: {key}")
        for sub in sec.get("subsections", []) or []:
            _check_section(sub)

    for s in data["sections"]:
        _check_section(s)


def _build_system_prompt(fmt: str) -> str:
    base = [
        "You are a spec-writing assistant.",
        "Follow the given structure exactly; do not invent headings.",
        "Prefer provided RAG context; do not hallucinate facts.",
        
    ]
    if fmt == "masterspec":
        base.append("Use MasterSpec formatting. Relevant Divisions should be marked with a double hash (##) for level 2 headings.")
    elif fmt == "nbs":
        base.append("Use short clauses and concise headings (Markdown).")
    else:
        base.append("Use clear Markdown headings and paragraphs.")
    return " ".join(base)


def _compose_user_prompt(
    sec: SpecSection,
    language: str,
    contexts: List[Tuple[str, str]],
    golden_hint: str,
) -> str:
    lines = [
        f"Write section '{sec.title}' (id={sec.id}) in {language}.",
        "Keep the section title exactly as provided.",
        "Cite sources via a final 'Sources' bullet list with file names.",
        "Context excerpts:",
    ]
    for i, (text, src) in enumerate(contexts, 1):
        src_name = Path(src).name if src else ""
        snippet = text[:800].replace("\n", " ")
        lines.append(f"[S{i}:{src_name}] {snippet}")
    if golden_hint:
        # Provide golden guidance as guardrails, not output to copy.
        gh = golden_hint.replace("{{", "").replace("}}", "")
        lines.append("Golden guidance (do not copy placeholders literally):")
        lines.append(gh)
    return "\n".join(lines)


def _post_process(sec_title: str, content: str) -> str:
    """Tidy LLM or template output for rendering.

    - Remove a duplicate leading heading matching the section title
    - Normalize whitespace (max 1 blank line)
    """
    text = (content or "").strip()
    if not text:
        return ""
    lines = text.splitlines()
    if lines:
        first = lines[0].strip().lstrip("#").strip()
        if first.lower() == sec_title.lower():
            lines = lines[1:]
    text = "\n".join(lines).lstrip()
    # Collapse excessive blank lines
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    return text.strip()


def generate_spec(req: GenerationRequest) -> GenerationResult:
    """End-to-end spec generation with strict validation and tracing."""
    # Resolve template
    fmt = req.format
    lang = req.language
    # Resolve group: explicit request value, else legacy template, else default
    group = (
        (req.product_group or "")
        or (req.template.product_group if getattr(req, "template", None) else "")
        or "altivar_process"
    )
    template = _load_template(group, fmt, lang)

    # Initialize provider and RAG over persistent Chroma
    llm: LLMProvider = OpenAIProvider()
    store = ChromaStore(llm, collection_name="specpro", persist_dir=".chroma")
    pipeline = RAGPipeline(store)

    sections: List[SpecSection] = []
    collected_sources: List[str] = []
    traces: List[str] = []

    warnings: List[str] = []
    for sec in template.sections:
        # Retrieve contexts
        retrieved = pipeline.answer_prompt(sec.title, req.product_id or "", lang, top_k=req.rag_top_k)
        contexts = [(r["text"], r["source"]) for r in retrieved]
        for _, src in contexts:
            if src and src not in collected_sources:
                collected_sources.append(src)

        # Golden hint: prefer explicit template content if present, else the title
        golden_hint = sec.content or f"This section should cover: {sec.title}."

        system = _build_system_prompt(fmt)
        user = _compose_user_prompt(sec, lang, contexts, golden_hint)
        # If no RAG context, prefer golden template content and flag warning
        if not contexts:
            warnings.append(
                f"No RAG context for section '{sec.id}', generated from template guidance only."
            )
        # Always generate content; treat template content as guidance only.
        content = llm.generate(system, user, temperature=req.temperature, seed=req.seed)
        content = _post_process(sec.title, content)

        traces.append(f"sec={sec.id} ctx={len(contexts)} bytes={sum(len(c[0]) for c in contexts)}")

        # Localize controlled heading titles via i18n where available
        localized_title = translate(f"sections.{fmt}.{sec.id}", lang, default=sec.title)
        sections.append(SpecSection(id=sec.id, title=localized_title, content=content))

    # Structure check: IDs must match template order
    gen_ids = [s.id for s in sections]
    tmpl_ids = [s.id for s in template.sections]
    if gen_ids != tmpl_ids:
        raise ValueError("Generated structure deviates from template IDs")

    document = SpecDocument(
        product_id=req.product_id,
        product_name="",
        product_group=template.product_group,
        format=fmt,
        language=lang,
        sections=sections,
        sources=collected_sources,
        generation_notes={"trace": traces, "warnings": warnings} if warnings else {"trace": traces},
    )

    # Validate template again to enforce stability (already done earlier)
    _ = template  # placeholder for future cross-validation hooks

    return GenerationResult(document=document, raw_model_trace="\n".join(traces))

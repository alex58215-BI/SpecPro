"""Loaders and text splitters for RAG ingestion.

Goals:
- Load from PDF or plain text (bytes or Path)
- Clean boilerplate (headers/footers/page numbers)
- Split recursively by headings/paragraph length for balanced chunks
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable, List, Tuple, Union


def _try_extract_pdf_text(path_or_bytes: Union[Path, bytes]) -> str:
    try:
        from pypdf import PdfReader  # type: ignore
    except Exception:
        return ""  # PDF extraction not available offline

    try:
        if isinstance(path_or_bytes, Path):
            reader = PdfReader(str(path_or_bytes))
        else:
            # pypdf can read from a byte stream
            import io

            reader = PdfReader(io.BytesIO(path_or_bytes))
        texts = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(texts)
    except Exception:
        return ""


def load_pdf_or_text(item: Union[Path, bytes]) -> Tuple[str, str]:
    """Return (text, source) for a Path or bytes.

    Source is a string path if available, else a virtual label.
    """
    if isinstance(item, Path):
        if item.suffix.lower() == ".pdf":
            txt = _try_extract_pdf_text(item)
            if not txt:
                # Fallback to raw read; may include binary gibberish
                try:
                    txt = item.read_text(encoding="utf-8", errors="ignore")
                except Exception:
                    txt = ""
        else:
            try:
                txt = item.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                txt = ""
        return txt, str(item)
    # bytes
    # Detect PDF via header
    if item[:4] == b"%PDF":
        txt = _try_extract_pdf_text(item)
        if not txt:
            try:
                txt = item.decode("utf-8", errors="ignore")
            except Exception:
                txt = ""
        return txt, "uploaded.pdf"
    try:
        return item.decode("utf-8", errors="ignore"), "uploaded.txt"
    except Exception:
        return "", "uploaded.bin"


def clean_text(text: str) -> str:
    # Remove common header/footer lines and page numbers
    lines = text.splitlines()
    cleaned: List[str] = []
    header_re = re.compile(r"^\s*(Page\s+\d+(\s+of\s+\d+)?)\s*$", re.I)
    for ln in lines:
        if header_re.match(ln):
            continue
        if ln.strip().isdigit():
            continue
        cleaned.append(ln.rstrip())
    return "\n".join(cleaned).strip()


def _split_on_headings(paragraphs: List[str]) -> List[str]:
    chunks: List[str] = []
    buf: List[str] = []
    for p in paragraphs:
        is_heading = bool(re.match(r"^(#+\s|[A-Z0-9 \-]{6,}$)", p.strip()))
        if is_heading and buf:
            chunks.append("\n\n".join(buf))
            buf = [p]
        else:
            buf.append(p)
    if buf:
        chunks.append("\n\n".join(buf))
    return chunks


def chunk_text(text: str, max_len: int = 1200, overlap: int = 200) -> List[str]:
    text = clean_text(text)
    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    initial = _split_on_headings(paragraphs)
    # Word-based packing into windows of ~max_len chars
    chunks: List[str] = []
    for block in initial:
        words = block.split()
        if not words:
            continue
        cur: List[str] = []
        cur_len = 0
        i = 0
        while i < len(words):
            w = words[i]
            if cur_len + len(w) + 1 > max_len and cur:
                chunks.append(" ".join(cur))
                # overlap
                if overlap > 0:
                    backtrack = max(0, len(cur) - overlap // 5)
                    cur = cur[backtrack:]
                    cur_len = sum(len(x) + 1 for x in cur)
                else:
                    cur = []
                    cur_len = 0
            cur.append(w)
            cur_len += len(w) + 1
            i += 1
        if cur:
            chunks.append(" ".join(cur))
    return [c.strip() for c in chunks if c.strip()]


def split_text(text: str, delimiter: str = "\n\n") -> List[str]:
    # Backwards-compat wrapper
    return [chunk.strip() for chunk in text.split(delimiter) if chunk.strip()]


def split_text(text: str, delimiter: str = "\n\n") -> List[str]:
    """Split ``text`` into chunks."""
    return [chunk.strip() for chunk in text.split(delimiter) if chunk.strip()]

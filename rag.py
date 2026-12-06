"""RAG pipeline: ingest → chunk → embed → store → retrieve → cite.

Kept separate from the chat/answer handler so each stage is easy to explain.
Embeddings here are simple term-frequency vectors (no external vector DB yet).
"""

from __future__ import annotations

import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_SOURCE = ROOT / "data" / "profile.md"

_TOKEN = re.compile(r"[a-z0-9+#.]{2,}", re.I)
_STOP = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "how",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "what",
    "when",
    "where",
    "who",
    "with",
    "you",
    "your",
}

# In-memory store filled by rebuild()
_STORE: list[dict] = []


def ingest(path: Path | str | None = None) -> str:
    source = Path(path) if path else DEFAULT_SOURCE
    return source.read_text(encoding="utf-8")


def chunk(text: str) -> list[dict]:
    chunks: list[dict] = []
    current_title = "Intro"
    current_lines: list[str] = []

    def flush():
        body = "\n".join(current_lines).strip()
        if not body:
            return
        chunks.append(
            {
                "id": f"chunk-{len(chunks) + 1}",
                "title": current_title,
                "text": body,
            }
        )

    for line in text.splitlines():
        if line.startswith("## "):
            flush()
            current_title = line[3:].strip()
            current_lines = []
        elif line.startswith("# "):
            flush()
            current_title = line[2:].strip()
            current_lines = []
        else:
            current_lines.append(line)
    flush()
    return chunks


def _tokens(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in _STOP]


def embed(text: str) -> dict[str, float]:
    counts: dict[str, float] = {}
    for tok in _tokens(text):
        counts[tok] = counts.get(tok, 0.0) + 1.0
    return counts


def store(chunks: list[dict]) -> list[dict]:
    """Replace the in-memory store with embedded chunks."""
    global _STORE
    built = []
    for item in chunks:
        built.append(
            {
                "id": item["id"],
                "title": item["title"],
                "text": item["text"],
                "embedding": embed(f"{item['title']} {item['text']}"),
            }
        )
    _STORE = built
    return list(_STORE)


def _cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    keys = set(a) | set(b)
    dot = sum(a.get(k, 0.0) * b.get(k, 0.0) for k in keys)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


def retrieve(question: str, top_k: int = 3) -> list[dict]:
    q = (question or "").strip()
    if not q:
        return []
    if not _STORE:
        rebuild()
    q_vec = embed(q)
    if not q_vec:
        return []

    scored = []
    for item in _STORE:
        score = _cosine(q_vec, item["embedding"])
        if score <= 0:
            continue
        scored.append(
            {
                "id": item["id"],
                "title": item["title"],
                "text": item["text"],
                "score": round(score, 4),
            }
        )
    scored.sort(key=lambda c: (-c["score"], c["id"]))
    return scored[: max(1, min(top_k, 10))]


def cite(hits: list[dict]) -> list[dict]:
    return [
        {"id": h["id"], "title": h["title"], "score": h.get("score", 0)}
        for h in hits
    ]


def rebuild(path: Path | str | None = None) -> dict:
    """Run the full pipeline into the in-memory store."""
    raw = ingest(path)
    pieces = chunk(raw)
    stored = store(pieces)
    return {"count": len(stored), "source": str(Path(path) if path else DEFAULT_SOURCE)}


def stored_chunks() -> list[dict]:
    if not _STORE:
        rebuild()
    return [{"id": c["id"], "title": c["title"], "text": c["text"]} for c in _STORE]


# Build once on import so the app has a ready index.
rebuild()

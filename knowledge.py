import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "data" / "profile.md"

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


def load_chunks():
    text = SOURCE.read_text(encoding="utf-8")
    chunks = []
    current_title = "Intro"
    current_lines = []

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


def _tokens(text: str) -> set[str]:
    return {t for t in _TOKEN.findall(text.lower()) if t not in _STOP}


def retrieve(question: str, top_k: int = 3):
    """Rank profile chunks by token overlap with the question."""
    q = (question or "").strip()
    if not q:
        return []
    q_tokens = _tokens(q)
    if not q_tokens:
        return []

    scored = []
    for chunk in load_chunks():
        title_tokens = _tokens(chunk["title"])
        body_tokens = _tokens(chunk["text"])
        title_hits = len(q_tokens & title_tokens)
        body_hits = len(q_tokens & body_tokens)
        score = title_hits * 3 + body_hits
        if score <= 0:
            continue
        scored.append(
            {
                "id": chunk["id"],
                "title": chunk["title"],
                "text": chunk["text"],
                "score": score,
            }
        )

    scored.sort(key=lambda c: (-c["score"], c["id"]))
    return scored[: max(1, min(top_k, 10))]

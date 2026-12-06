"""Inline eval: score candidate answers and pick the best."""

from __future__ import annotations

import re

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
    "i",
    "my",
}


def _tokens(text: str) -> set[str]:
    return {t for t in _TOKEN.findall((text or "").lower()) if t not in _STOP}


def score_answer(question: str, answer: str, hits: list) -> float:
    """Higher is better: overlap with question + grounding in retrieved context."""
    q = _tokens(question)
    a = _tokens(answer)
    if not a:
        return 0.0

    ctx = set()
    for hit in hits or []:
        ctx |= _tokens(hit.get("title", ""))
        ctx |= _tokens(hit.get("text", ""))

    q_hits = len(q & a)
    grounded = len(a & ctx)
    # Prefer answers that stay on the question and stick to retrieved words.
    length_penalty = max(0.0, (len(a) - 80) * 0.01)
    return q_hits * 2.0 + grounded * 1.0 - length_penalty


def rank_candidates(question: str, candidates: list[dict], hits: list) -> list[dict]:
    """
    candidates: [{text, source}]
    returns same items with score, best first.
    """
    ranked = []
    seen = set()
    for item in candidates:
        text = (item.get("text") or "").strip()
        if not text:
            continue
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        ranked.append(
            {
                "text": text,
                "source": item.get("source", "unknown"),
                "score": round(score_answer(question, text, hits), 3),
            }
        )
    ranked.sort(key=lambda c: (-c["score"], c["source"], c["text"]))
    return ranked

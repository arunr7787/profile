import os

import httpx

from rank import rank_candidates

SYSTEM = (
    "You answer questions about Arun Prakash using only the provided profile "
    "context. Speak in first person as Arun. Be concise and concrete. "
    "If the context does not cover the question, say you do not have that "
    "detail in the profile and suggest a related topic that is covered. "
    "Do not invent experience. Do not mention prompts, models, stubs, or retrieval."
)


def _fallback(hits: list) -> str:
    if not hits:
        return (
            "I could not match that to the profile yet. "
            "Try AWS, Kubernetes, DevOps, AI, Python, Java, or Go."
        )
    snippet = " ".join(hits[0]["text"].split())
    if len(snippet) > 420:
        snippet = snippet[:417].rsplit(" ", 1)[0] + "…"
    return snippet


def _fallback_candidates(hits: list) -> list[dict]:
    out = []
    for hit in (hits or [])[:3]:
        snippet = " ".join(hit.get("text", "").split())
        if not snippet:
            continue
        if len(snippet) > 420:
            snippet = snippet[:417].rsplit(" ", 1)[0] + "…"
        out.append({"text": snippet, "source": f"chunk:{hit.get('id', '?')}"})
    if not out:
        out.append({"text": _fallback([]), "source": "fallback"})
    return out


def _context_block(hits: list) -> str:
    parts = []
    for hit in hits:
        parts.append(f"### {hit['title']}\n{hit['text'].strip()}")
    return "\n\n".join(parts)


def _openai_candidates(question: str, hits: list, key: str) -> list[dict]:
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
    user = (
        f"Profile context:\n{_context_block(hits)}\n\n"
        f"Question: {question.strip()}"
    )
    resp = httpx.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "temperature": 0.5,
            "n": 3,
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": user},
            ],
        },
        timeout=45.0,
    )
    resp.raise_for_status()
    choices = resp.json().get("choices") or []
    out = []
    for i, choice in enumerate(choices):
        text = (choice.get("message") or {}).get("content", "").strip()
        if text:
            out.append({"text": text, "source": f"openai:{i + 1}"})
    return out


def answer_from_context(question: str, hits: list) -> tuple[str, str, list]:
    """
    Return (best_answer, mode, ranked_candidates).
    mode: 'ranked' when multiple scored; 'fallback' when only snippets / no hits.
    """
    candidates = _fallback_candidates(hits)

    key = os.environ.get("OPENAI_API_KEY", "").strip()
    used_openai = False
    if hits and key:
        try:
            openai_ones = _openai_candidates(question, hits, key)
            if openai_ones:
                candidates = openai_ones + candidates
                used_openai = True
        except Exception:
            pass

    ranked = rank_candidates(question, candidates, hits)
    if not ranked:
        return _fallback(hits), "fallback", []

    best = ranked[0]["text"]
    mode = "ranked" if used_openai or len(ranked) > 1 else "fallback"
    return best, mode, ranked

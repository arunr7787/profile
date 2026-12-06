import os

import httpx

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


def _context_block(hits: list) -> str:
    parts = []
    for hit in hits:
        parts.append(f"### {hit['title']}\n{hit['text'].strip()}")
    return "\n\n".join(parts)


def answer_from_context(question: str, hits: list) -> tuple[str, str]:
    """Return (answer, mode) where mode is 'openai' or 'fallback'."""
    if not hits:
        return _fallback(hits), "fallback"

    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        return _fallback(hits), "fallback"

    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
    user = (
        f"Profile context:\n{_context_block(hits)}\n\n"
        f"Question: {question.strip()}"
    )
    try:
        resp = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "temperature": 0.2,
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": user},
                ],
            },
            timeout=30.0,
        )
        resp.raise_for_status()
        text = resp.json()["choices"][0]["message"]["content"].strip()
        if not text:
            return _fallback(hits), "fallback"
        return text, "openai"
    except Exception:
        return _fallback(hits), "fallback"

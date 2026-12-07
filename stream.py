"""SSE helpers for streaming ask answers to the chat UI."""

from __future__ import annotations

import json
from typing import Iterable, Iterator


def chunk_text(text: str, size: int = 24) -> Iterator[str]:
    """Yield small pieces so the UI can render a token-like stream."""
    s = text or ""
    if not s:
        yield ""
        return
    i = 0
    n = len(s)
    while i < n:
        j = min(i + size, n)
        # Prefer breaking on whitespace when nearby
        if j < n:
            space = s.rfind(" ", i, j + 8)
            if space > i:
                j = space + 1
        yield s[i:j]
        i = j


def sse_event(event: str, data: dict | str) -> str:
    payload = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
    return f"event: {event}\ndata: {payload}\n\n"


def iter_answer_sse(answer: str, done: dict) -> Iterable[str]:
    yield sse_event("meta", {"mode": done.get("mode"), "streaming": True})
    for part in chunk_text(answer):
        if part:
            yield sse_event("token", {"text": part})
    yield sse_event("done", done)

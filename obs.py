"""Local bot observability: latency, retrieval hits, tokens, failures."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parent
LOG_PATH = ROOT / "data" / "obs.jsonl"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def log_event(event: dict[str, Any]) -> None:
    row = {"ts": _now(), **event}
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def estimate_tokens(text: str) -> int:
    """Rough local estimate (~4 chars/token). Good enough without provider usage."""
    if not text:
        return 0
    return max(1, len(text) // 4)


def recent(limit: int = 50) -> list[dict]:
    if not LOG_PATH.is_file():
        return []
    lines = LOG_PATH.read_text(encoding="utf-8").splitlines()
    rows = []
    for line in lines[-max(1, limit) :]:
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    rows.reverse()
    return rows


class Timer:
    def __init__(self) -> None:
        self.t0 = time.perf_counter()

    def ms(self) -> int:
        return int((time.perf_counter() - self.t0) * 1000)


def log_ask(
    *,
    question: str,
    mode: str,
    answer: str,
    sources: list,
    candidates: list,
    latency_ms: int,
    error: Optional[str] = None,
    tools: Optional[list] = None,
) -> None:
    log_event(
        {
            "route": "ask",
            "ok": error is None,
            "error": error,
            "latency_ms": latency_ms,
            "mode": mode,
            "question_chars": len(question or ""),
            "answer_chars": len(answer or ""),
            "tokens_in_est": estimate_tokens(question),
            "tokens_out_est": estimate_tokens(answer),
            "retrieval_hits": [
                {"id": s.get("id"), "title": s.get("title"), "score": s.get("score")}
                for s in (sources or [])[:5]
            ],
            "candidate_count": len(candidates or []),
            "top_candidate_score": (candidates[0].get("score") if candidates else None),
            "tools": [
                {"name": t.get("name"), "arguments": t.get("arguments")}
                for t in (tools or [])[:5]
            ],
        }
    )


def log_retrieve(
    *,
    question: str,
    sources: list,
    latency_ms: int,
    error: Optional[str] = None,
) -> None:
    log_event(
        {
            "route": "retrieve",
            "ok": error is None,
            "error": error,
            "latency_ms": latency_ms,
            "question_chars": len(question or ""),
            "tokens_in_est": estimate_tokens(question),
            "retrieval_hits": [
                {"id": s.get("id"), "title": s.get("title"), "score": s.get("score")}
                for s in (sources or [])[:5]
            ],
            "hit_count": len(sources or []),
        }
    )

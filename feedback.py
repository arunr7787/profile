"""Store thumbs up/down on ask answers for later eval tuning."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parent
LOG_PATH = ROOT / "data" / "feedback.jsonl"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def save_feedback(
    *,
    rating: str,
    question: str,
    answer: str,
    mode: Optional[str] = None,
) -> dict[str, Any]:
    if rating not in ("up", "down"):
        raise ValueError("rating must be up or down")
    row = {
        "ts": _now(),
        "rating": rating,
        "question": (question or "")[:2000],
        "answer": (answer or "")[:4000],
        "mode": mode or "",
    }
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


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

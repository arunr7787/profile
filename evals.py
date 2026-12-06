"""Fixed-question eval harness with score history over time."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from answers import answer_from_context
from rag import retrieve

ROOT = Path(__file__).resolve().parent
CASES_PATH = ROOT / "data" / "evals.json"
HISTORY_PATH = ROOT / "data" / "eval_history.jsonl"


def load_cases() -> list[dict]:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))


def theme_hits(answer: str, themes: list[str]) -> list[str]:
    text = (answer or "").lower()
    return [t for t in themes if t.lower() in text]


def score_case(answer: str, themes: list[str]) -> dict:
    matched = theme_hits(answer, themes)
    total = max(1, len(themes))
    ratio = len(matched) / total
    passed = len(matched) >= 1
    return {
        "matched": matched,
        "matched_count": len(matched),
        "theme_count": len(themes),
        "ratio": round(ratio, 3),
        "pass": passed,
    }


def run_evals() -> dict:
    cases = load_cases()
    results = []
    for case in cases:
        question = case["question"]
        hits = retrieve(question, top_k=3)
        answer, mode, _ranked, _tools = answer_from_context(question, hits)
        scored = score_case(answer, case.get("themes") or [])
        results.append(
            {
                "id": case["id"],
                "question": question,
                "mode": mode,
                "answer": answer,
                "pass": scored["pass"],
                "matched": scored["matched"],
                "ratio": scored["ratio"],
            }
        )

    passed = sum(1 for r in results if r["pass"])
    summary = {
        "ok": True,
        "ran_at": datetime.now(timezone.utc).isoformat(),
        "total": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "pass_rate": round(passed / max(1, len(results)), 3),
        "results": results,
    }
    _append_history(summary)
    return summary


def _append_history(summary: dict) -> None:
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    slim = {
        "ran_at": summary["ran_at"],
        "total": summary["total"],
        "passed": summary["passed"],
        "failed": summary["failed"],
        "pass_rate": summary["pass_rate"],
        "cases": [
            {
                "id": r["id"],
                "pass": r["pass"],
                "ratio": r["ratio"],
                "matched": r["matched"],
            }
            for r in summary["results"]
        ],
    }
    with HISTORY_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(slim) + "\n")


def history(limit: int = 20) -> list[dict]:
    if not HISTORY_PATH.is_file():
        return []
    lines = HISTORY_PATH.read_text(encoding="utf-8").splitlines()
    rows = []
    for line in lines[-max(1, limit) :]:
        line = line.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    rows.reverse()
    return rows

"""Run the eval questions across prompt/model variants and compare scores."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from answers import SYSTEM, complete, default_model
from evals import load_cases, score_case
from obs import Timer
from rag import retrieve

ROOT = Path(__file__).resolve().parent
VARIANTS_PATH = ROOT / "data" / "variants.json"
HISTORY_PATH = ROOT / "data" / "ab_history.jsonl"
NO_KEY = "OPENAI_API_KEY is not set, so no model was called and nothing was compared."


def load_variants() -> list[dict]:
    rows = json.loads(VARIANTS_PATH.read_text(encoding="utf-8"))
    return [
        {
            "id": row["id"],
            "label": row.get("label") or row["id"],
            "model": row.get("model") or default_model(),
            "prompt": row.get("prompt") or SYSTEM,
        }
        for row in rows
    ]


def pick_variants(ids: Optional[list[str]] = None) -> list[dict]:
    variants = load_variants()
    if not ids:
        return variants
    by_id = {v["id"]: v for v in variants}
    unknown = [i for i in ids if i not in by_id]
    if unknown:
        raise ValueError(f"Unknown variant: {', '.join(unknown)}")
    picked = [by_id[i] for i in dict.fromkeys(ids)]
    if len(picked) < 2:
        raise ValueError("Pick at least two variants")
    return picked


def _run_case(variant: dict, case: dict, hits: list, key: str) -> dict:
    timer = Timer()
    try:
        answer, tokens = complete(
            variant["prompt"], variant["model"], case["question"], hits, key
        )
    except Exception as exc:
        return {"id": case["id"], "error": str(exc)[:200]}
    scored = score_case(answer, case.get("themes") or [])
    return {
        "id": case["id"],
        "answer": answer,
        "pass": scored["pass"],
        "ratio": scored["ratio"],
        "matched": scored["matched"],
        "latency_ms": timer.ms(),
        "tokens": tokens,
    }


def _summarize(variant: dict, results: list[dict]) -> dict:
    scored = [r for r in results if "error" not in r]
    count = len(scored)
    return {
        "id": variant["id"],
        "label": variant["label"],
        "model": variant["model"],
        "complete": count == len(results),
        "errors": len(results) - count,
        "passed": sum(1 for r in scored if r["pass"]),
        "total": len(results),
        "avg_ratio": round(sum(r["ratio"] for r in scored) / count, 3) if count else None,
        "avg_latency_ms": round(sum(r["latency_ms"] for r in scored) / count) if count else None,
        "tokens": sum(r["tokens"] for r in scored),
        "results": results,
    }


def pick_winner(rows: list[dict]) -> Optional[str]:
    """Best theme coverage, then passes. None on a tie or too few full runs."""
    full = [r for r in rows if r["complete"]]
    if len(full) < 2:
        return None
    full.sort(key=lambda r: (r["avg_ratio"], r["passed"]), reverse=True)
    best, second = full[0], full[1]
    if (best["avg_ratio"], best["passed"]) == (second["avg_ratio"], second["passed"]):
        return None
    return best["id"]


def run_ab(ids: Optional[list[str]] = None) -> dict:
    variants = pick_variants(ids)
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        return {
            "ok": True,
            "ran": False,
            "reason": NO_KEY,
            "variants": [{k: v[k] for k in ("id", "label", "model")} for v in variants],
        }

    cases = load_cases()
    hits = {c["id"]: retrieve(c["question"], top_k=3) for c in cases}
    rows = [
        _summarize(v, [_run_case(v, c, hits[c["id"]], key) for c in cases])
        for v in variants
    ]
    summary = {
        "ok": True,
        "ran": True,
        "ran_at": datetime.now(timezone.utc).isoformat(),
        "winner": pick_winner(rows),
        "variants": rows,
    }
    _append_history(summary)
    return summary


def _append_history(summary: dict) -> None:
    slim = {
        "ran_at": summary["ran_at"],
        "winner": summary["winner"],
        "variants": [
            {k: v for k, v in row.items() if k != "results"} for row in summary["variants"]
        ],
    }
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(slim) + "\n")


def history(limit: int = 20) -> list[dict]:
    if not HISTORY_PATH.is_file():
        return []
    lines = HISTORY_PATH.read_text(encoding="utf-8").splitlines()
    rows = [json.loads(line) for line in lines[-max(1, limit) :] if line.strip()]
    rows.reverse()
    return rows

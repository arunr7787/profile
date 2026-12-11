#!/usr/bin/env python3
"""Compare prompt/model variants on the eval questions.

Usage: python3 scripts/run_ab.py [variant-id variant-id ...]
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ab import run_ab


def main() -> int:
    try:
        summary = run_ab(sys.argv[1:] or None)
    except ValueError as exc:
        print(f"FAIL  {exc}")
        return 2
    if not summary["ran"]:
        print(f"SKIP  {summary['reason']}")
        return 0
    print(f"{'variant':<14}{'model':<16}{'passed':<8}{'score':<7}{'ms':<7}{'tokens':<8}errors")
    for row in summary["variants"]:
        passed = f"{row['passed']}/{row['total']}"
        score = "-" if row["avg_ratio"] is None else row["avg_ratio"]
        latency = "-" if row["avg_latency_ms"] is None else row["avg_latency_ms"]
        print(
            f"{row['id']:<14}{row['model']:<16}{passed:<8}{score!s:<7}"
            f"{latency!s:<7}{row['tokens']:<8}{row['errors']}"
        )
    print(f"winner: {summary['winner'] or 'none (tie or incomplete runs)'}")
    return 0 if all(r["complete"] for r in summary["variants"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())

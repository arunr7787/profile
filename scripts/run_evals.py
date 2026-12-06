#!/usr/bin/env python3
"""Run the fixed-question eval harness and print a short summary."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evals import history, run_evals


def main() -> int:
    summary = run_evals()
    print(
        f"OK  evals {summary['passed']}/{summary['total']} passed "
        f"(rate={summary['pass_rate']})"
    )
    for row in summary["results"]:
        mark = "PASS" if row["pass"] else "FAIL"
        print(f"  {mark}  {row['id']}: matched={row['matched']}")
    recent = history(limit=3)
    if len(recent) > 1:
        print("Recent pass rates:", ", ".join(str(r["pass_rate"]) for r in recent))
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

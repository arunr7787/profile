#!/usr/bin/env python3
"""Run the fixed-question eval harness and print a short summary."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evals import history, run_evals


def write_job_summary(summary: dict, path: str) -> None:
    """Table shown on the GitHub Actions run page."""
    lines = [
        f"### Evals: {summary['passed']}/{summary['total']} passed",
        "",
        "| Case | Result | Matched themes |",
        "|------|--------|----------------|",
    ]
    for row in summary["results"]:
        mark = "pass" if row["pass"] else "FAIL"
        lines.append(f"| {row['id']} | {mark} | {', '.join(row['matched'])} |")
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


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
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        write_job_summary(summary, summary_path)
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

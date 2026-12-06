#!/usr/bin/env python3
"""Reload profile docs into the in-memory RAG store."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from rag import rebuild


def main() -> int:
    parser = argparse.ArgumentParser(description="Reindex profile knowledge base")
    parser.add_argument(
        "--source",
        default=None,
        help="Markdown file to ingest (default: data/profile.md)",
    )
    args = parser.parse_args()
    info = rebuild(args.source)
    print(f"OK  reindexed {info['count']} chunks from {info['source']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

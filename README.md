# Profile

Personal site. FastAPI serves the static page.

```bash
python3 -m pip install -r requirements.txt
python3 -m uvicorn app:app --host 0.0.0.0 --port 8899
```

Open http://localhost:8899 (or http://bots:8899 on Tailscale).

Profile text lives in `data/profile.md`. The RAG pipeline in `rag.py` runs
ingest → chunk → embed → store → retrieve → cite (term-frequency vectors in memory).

- `GET /api/chunks` — stored chunks
- `POST /api/retrieve` — top matches + sources
- `POST /api/ask` — answer from retrieved chunks. With `OPENAI_API_KEY` set it uses
  OpenAI (`OPENAI_MODEL`, default `gpt-4o-mini`); otherwise a short snippet from the
  top match. Chat UI is separate from the pipeline module.
- `POST /admin/reindex` — reload `data/profile.md` into the store (optional
  `REINDEX_TOKEN` via `X-Reindex-Token`). CLI: `python3 scripts/reindex.py`.

## Checks

```bash
python3 tests/smoke_test.py
python3 tests/smoke_test.py --live
```

`--live` also hits the running server on port 8899 (UI + CSS).

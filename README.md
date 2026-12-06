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
- `POST /api/ask` — retrieve chunks, build a few candidate answers, score/rank,
  return the best. With `OPENAI_API_KEY` set it asks OpenAI for 3 variants
  (`OPENAI_MODEL`, default `gpt-4o-mini`) plus chunk snippets; otherwise it ranks
  snippets only. Response includes `candidates` scores. Chat UI shows the winner.
- `POST /admin/reindex` — reload `data/profile.md` into the store (optional
  `REINDEX_TOKEN` via `X-Reindex-Token`). CLI: `python3 scripts/reindex.py`.
- `POST /admin/evals` — run fixed questions in `data/evals.json`, score theme
  hits, append to `data/eval_history.jsonl`. CLI: `python3 scripts/run_evals.py`.
- `GET /admin/evals/history` — recent pass rates over time.
- `GET /admin/obs` — recent ask/retrieve logs (latency_ms, retrieval hits, token
  estimates, errors) from `data/obs.jsonl`.

## Checks

```bash
python3 tests/smoke_test.py
python3 tests/smoke_test.py --live
```

`--live` also hits the running server on port 8899 (UI + CSS).

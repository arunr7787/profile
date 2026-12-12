# Profile

Personal site for Arun Prakash — Cloud DevOps Platform Engineer and AI Engineer.
FastAPI serves the pages plus a small profile Q&A stack (RAG, tools, evals).

## Run

Needs Python 3.10+.

```bash
python3 -m pip install -r requirements.txt
cp .env.example .env   # optional — edit keys
python3 -m uvicorn app:app --host 0.0.0.0 --port 8899
```

| Where | URL |
|-------|-----|
| Local | http://127.0.0.1:8899 |
| Tailscale (mobile) | http://bots:8899 |

Port **8899**, bind **0.0.0.0** so LAN and Tailscale both work. On the Mac Mini
the app usually runs under LaunchAgent `com.arunr.profile-app`.

## Environment

| Variable | Required | Purpose |
|----------|----------|---------|
| `OPENAI_API_KEY` | No | AI answers for questions without a prepared one; without it the chat says it is not covered |
| `OPENAI_MODEL` | No | Default `gpt-4o-mini` |
| `REINDEX_TOKEN` | No | If set, `/admin/*` needs header `X-Reindex-Token` |

See `.env.example`. Do not commit `.env` or real keys.

## Knowledge / RAG

Profile text lives in `data/profile.md`. `rag.py` runs
ingest → chunk → embed → store → retrieve → cite (term-frequency vectors).

Reindex after editing the profile:

```bash
python3 scripts/reindex.py
# or POST /admin/reindex
```

## Main routes

- `GET /health` — liveness
- `GET /api/chunks` — stored chunks
- `POST /api/retrieve` — top matches + sources
- `GET /api/chat/start` — greeting and suggested questions
- `POST /api/ask` — chat reply (JSON): prepared answer, else AI, else "not covered"
- `POST /api/ask/stream` — same answer as SSE (`meta` / `token` / `done`); home chat uses this
- `GET /api/tools` — allowlisted tools (`list_roles`, `skills_for`, `contact`)
- `POST /api/tools/run` — run one tool
- `POST /api/feedback` — thumbs up/down (`rating`: `up`|`down`) for eval tuning
- `POST /admin/reindex` — reload knowledge store
- `POST /admin/evals` — golden questions in `data/evals.json`
- `GET /admin/evals/history` — pass rates over time
- `GET /admin/ab` — A/B variants and past runs
- `POST /admin/ab` — compare variants on the eval questions
- `GET /admin/obs` — ask/retrieve logs (`data/obs.jsonl`)
- `GET /admin/feedback` — recent feedback (`data/feedback.jsonl`)

## Chat

`js/chat.js` adds the "Ask me" button to every page. Prepared answers live in
`data/faq.json` (`faq.py` matches them). The model is only called for questions
about Arun that have no prepared answer, and only when `OPENAI_API_KEY` is set.
General topics ("explain AWS") are refused.

Guardrails on ask: refuse jailbreaks, off-topic, and private PII requests
(`mode: guarded`).

## Prompt / model A/B

`data/variants.json` lists the variants (`prompt` and `model` are optional and
default to the live ones). Every variant answers the same questions with the
same retrieved context, and is scored on theme coverage, passes, latency and
tokens. A variant with failed calls cannot win.

```bash
python3 scripts/run_ab.py                      # all variants
python3 scripts/run_ab.py baseline small-model # just two
```

Needs `OPENAI_API_KEY`. Without it the run is reported as skipped and no scores
are produced.

## Checks

```bash
python3 tests/smoke_test.py
python3 tests/smoke_test.py --live
python3 tests/smoke_test.py --live-only
```

`--live` / `--live-only` hit the process on port 8899 (UI, CSS, APIs).

## CI

`.github/workflows/evals.yml` runs the smoke checks and the eval suite on every
push to `main`, on pull requests, every Monday, and by hand from the Actions
tab. The job fails if any eval case fails; the run page shows a per-case table.

It needs no secrets: without `OPENAI_API_KEY` the answers come from retrieval
and tools, so CI checks those and not model output.

# Profile

Personal site. FastAPI serves the static page.

```bash
python3 -m pip install -r requirements.txt
python3 -m uvicorn app:app --host 0.0.0.0 --port 8899
```

Open http://localhost:8899 (or http://bots:8899 on Tailscale).

Profile text lives in `data/profile.md` and is exposed as chunks at `/api/chunks`.
`POST /api/retrieve` scores those chunks against a question and returns the top matches.
`POST /api/ask` answers from retrieved chunks. With `OPENAI_API_KEY` set it uses
OpenAI (`OPENAI_MODEL`, default `gpt-4o-mini`); otherwise it returns a short
snippet from the top match.

## Checks

```bash
python3 tests/smoke_test.py
python3 tests/smoke_test.py --live
```

`--live` also hits the running server on port 8899 (UI + CSS).

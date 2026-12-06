from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from answers import answer_from_context
from evals import history as eval_history
from evals import run_evals
from rag import cite, rebuild, retrieve, stored_chunks

ROOT = Path(__file__).resolve().parent

PAGES = {
    "platform": "platform.html",
    "kubernetes": "kubernetes.html",
    "ai-infra": "ai-infra.html",
    "coding": "coding.html",
    "reliability": "reliability.html",
    "about": "about.html",
}

app = FastAPI()


class RetrieveRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=3, ge=1, le=10)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class ReindexRequest(BaseModel):
    source: Optional[str] = None


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/api/chunks")
def chunks():
    items = stored_chunks()
    return {"count": len(items), "chunks": items}


@app.post("/api/retrieve")
def retrieve_chunks(body: RetrieveRequest):
    items = retrieve(body.question, top_k=body.top_k)
    return {
        "question": body.question.strip(),
        "count": len(items),
        "chunks": items,
        "sources": cite(items),
    }


@app.post("/api/ask")
def ask(body: AskRequest):
    question = body.question.strip()
    hits = retrieve(question, top_k=3)
    answer, mode, ranked = answer_from_context(question, hits)
    return {
        "question": question,
        "answer": answer,
        "mode": mode,
        "sources": cite(hits),
        "candidates": [
            {"source": c["source"], "score": c["score"]} for c in ranked
        ],
    }


def _check_admin_token(x_reindex_token: Optional[str]) -> None:
    expected = os.environ.get("REINDEX_TOKEN", "").strip()
    if expected and (x_reindex_token or "") != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")


@app.post("/admin/reindex")
def admin_reindex(
    body: Optional[ReindexRequest] = None,
    x_reindex_token: Optional[str] = Header(default=None),
):
    _check_admin_token(x_reindex_token)
    source = body.source if body else None
    if source:
        path = Path(source)
        if not path.is_file():
            path = ROOT / source
        if not path.is_file():
            raise HTTPException(status_code=404, detail="Source not found")
        info = rebuild(path)
    else:
        info = rebuild()
    return {"ok": True, **info}


@app.post("/admin/evals")
def admin_evals(x_reindex_token: Optional[str] = Header(default=None)):
    _check_admin_token(x_reindex_token)
    return run_evals()


@app.get("/admin/evals/history")
def admin_evals_history(
    limit: int = 20,
    x_reindex_token: Optional[str] = Header(default=None),
):
    _check_admin_token(x_reindex_token)
    rows = eval_history(limit=max(1, min(limit, 100)))
    return {"count": len(rows), "runs": rows}


@app.get("/")
def home():
    return FileResponse(ROOT / "index.html")


@app.get("/{page}")
def page_view(page: str):
    filename = PAGES.get(page)
    if not filename:
        raise HTTPException(status_code=404, detail="Not found")
    path = ROOT / filename
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(path)


app.mount("/css", StaticFiles(directory=ROOT / "css"), name="css")

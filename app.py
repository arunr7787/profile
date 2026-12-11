from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ab import history as ab_history
from ab import load_variants, run_ab
from answers import ai_answer
from evals import history as eval_history
from evals import run_evals
from feedback import recent as feedback_recent
from feedback import save_feedback
from faq import GREETING, OUT_OF_SCOPE, not_covered, prepared_reply, starters
from guardrails import check_unsafe
from obs import Timer, log_ask, log_retrieve, recent as obs_recent
from rag import cite, rebuild, retrieve, stored_chunks
from stream import iter_answer_sse
from tools import TOOL_SPECS, run_tool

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


class ToolRunRequest(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    arguments: Optional[dict] = None


class AbRequest(BaseModel):
    variants: Optional[list[str]] = None


class ReindexRequest(BaseModel):
    source: Optional[str] = None


class FeedbackRequest(BaseModel):
    rating: str = Field(pattern="^(up|down)$")
    question: str = Field(default="", max_length=2000)
    answer: str = Field(default="", max_length=4000)
    mode: Optional[str] = Field(default=None, max_length=64)


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/api/chunks")
def chunks():
    items = stored_chunks()
    return {"count": len(items), "chunks": items}


@app.post("/api/retrieve")
def retrieve_chunks(body: RetrieveRequest):
    timer = Timer()
    question = body.question.strip()
    try:
        items = retrieve(question, top_k=body.top_k)
        sources = cite(items)
        log_retrieve(
            question=question,
            sources=sources,
            latency_ms=timer.ms(),
        )
        return {
            "question": question,
            "count": len(items),
            "chunks": items,
            "sources": sources,
        }
    except Exception as exc:
        log_retrieve(
            question=question,
            sources=[],
            latency_ms=timer.ms(),
            error=str(exc),
        )
        raise


@app.get("/api/tools")
def list_tools():
    tools = [
        {
            "name": t["function"]["name"],
            "description": t["function"]["description"],
            "parameters": t["function"].get("parameters") or {},
        }
        for t in TOOL_SPECS
    ]
    return {"count": len(tools), "tools": tools}


@app.post("/api/tools/run")
def tools_run(body: ToolRunRequest):
    name = body.name.strip()
    allowed = {t["function"]["name"] for t in TOOL_SPECS}
    if name not in allowed:
        raise HTTPException(status_code=400, detail="Unknown tool")
    result = run_tool(name, body.arguments or {})
    return {"name": name, "arguments": body.arguments or {}, "result": result}


def _ai_reply(question: str) -> dict[str, Any]:
    hits = retrieve(question, top_k=5) or stored_chunks()
    found = ai_answer(question, hits)
    if not found:
        return not_covered()
    answer, ranked, tools_used = found
    if "OUT_OF_SCOPE" in answer:
        return {**not_covered(), "answer": OUT_OF_SCOPE, "mode": "guarded", "guardrail": "off_topic"}
    return {
        "answer": answer,
        "mode": "ai",
        "guardrail": "",
        "suggestions": starters()[:3],
        "sources": cite(hits[:3]) if "score" in hits[0] else [],
        "candidates": [{"source": c["source"], "score": c["score"]} for c in ranked],
        "tools": tools_used,
    }


def _ask_payload(question: str, timer: Timer) -> dict[str, Any]:
    blocked = check_unsafe(question)
    if blocked:
        reply = {
            "answer": blocked["message"],
            "mode": "guarded",
            "guardrail": blocked["reason"],
            "suggestions": starters()[:3],
        }
    else:
        reply = prepared_reply(question) or _ai_reply(question)

    payload = {"question": question, "sources": [], "candidates": [], "tools": [], **reply}
    log_ask(
        question=question,
        mode=payload["mode"],
        answer=payload["answer"],
        sources=payload["sources"],
        candidates=payload["candidates"],
        latency_ms=timer.ms(),
        tools=[{"name": t["name"], "arguments": t.get("arguments") or {}} for t in payload["tools"]],
    )
    return payload


@app.get("/api/chat/start")
def chat_start():
    return {"greeting": GREETING, "suggestions": starters()}


@app.post("/api/ask")
def ask(body: AskRequest):
    timer = Timer()
    question = body.question.strip()
    try:
        return _ask_payload(question, timer)
    except Exception as exc:
        log_ask(
            question=question,
            mode="error",
            answer="",
            sources=[],
            candidates=[],
            latency_ms=timer.ms(),
            error=str(exc),
        )
        raise


@app.post("/api/feedback")
def feedback(body: FeedbackRequest):
    try:
        row = save_feedback(
            rating=body.rating,
            question=body.question,
            answer=body.answer,
            mode=body.mode,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"ok": True, "rating": row["rating"], "ts": row["ts"]}


@app.post("/api/ask/stream")
def ask_stream(body: AskRequest):
    timer = Timer()
    question = body.question.strip()

    def event_gen():
        try:
            payload = _ask_payload(question, timer)
            yield from iter_answer_sse(payload.get("answer") or "", payload)
        except Exception as exc:
            log_ask(
                question=question,
                mode="error",
                answer="",
                sources=[],
                candidates=[],
                latency_ms=timer.ms(),
                error=str(exc),
            )
            yield from iter_answer_sse(
                "Could not answer right now. Try again in a moment.",
                {
                    "question": question,
                    "answer": "Could not answer right now. Try again in a moment.",
                    "mode": "error",
                    "sources": [],
                    "candidates": [],
                    "tools": [],
                },
            )

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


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


@app.get("/admin/ab")
def admin_ab(
    limit: int = 10,
    x_reindex_token: Optional[str] = Header(default=None),
):
    _check_admin_token(x_reindex_token)
    variants = [{k: v[k] for k in ("id", "label", "model")} for v in load_variants()]
    return {"variants": variants, "runs": ab_history(limit=max(1, min(limit, 100)))}


@app.post("/admin/ab")
def admin_ab_run(
    body: Optional[AbRequest] = None,
    x_reindex_token: Optional[str] = Header(default=None),
):
    _check_admin_token(x_reindex_token)
    try:
        return run_ab(body.variants if body else None)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/admin/obs")
def admin_obs(
    limit: int = 50,
    x_reindex_token: Optional[str] = Header(default=None),
):
    _check_admin_token(x_reindex_token)
    rows = obs_recent(limit=max(1, min(limit, 200)))
    return {"count": len(rows), "events": rows}


@app.get("/admin/feedback")
def admin_feedback(
    limit: int = 50,
    x_reindex_token: Optional[str] = Header(default=None),
):
    _check_admin_token(x_reindex_token)
    rows = feedback_recent(limit=max(1, min(limit, 200)))
    return {"count": len(rows), "feedback": rows}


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
app.mount("/js", StaticFiles(directory=ROOT / "js"), name="js")

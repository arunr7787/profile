from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from knowledge import load_chunks, retrieve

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


def _stub_answer(question: str, hits: list) -> str:
    if not hits:
        return (
            "I could not match that to the profile yet. "
            "Try AWS, Kubernetes, DevOps, AI, Python, Java, or Go."
        )
    top = hits[0]
    snippet = " ".join(top["text"].split())
    if len(snippet) > 320:
        snippet = snippet[:317].rsplit(" ", 1)[0] + "…"
    related = ", ".join(h["title"] for h in hits[1:])
    lines = [f"From {top['title']}: {snippet}"]
    if related:
        lines.append(f"Also related: {related}.")
    lines.append("Model-backed answers are next; this is a stub grounded on retrieved sections.")
    return "\n\n".join(lines)


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/api/chunks")
def chunks():
    items = load_chunks()
    return {"count": len(items), "chunks": items}


@app.post("/api/retrieve")
def retrieve_chunks(body: RetrieveRequest):
    items = retrieve(body.question, top_k=body.top_k)
    return {
        "question": body.question.strip(),
        "count": len(items),
        "chunks": items,
    }


@app.post("/api/ask")
def ask(body: AskRequest):
    question = body.question.strip()
    hits = retrieve(question, top_k=3)
    return {
        "question": question,
        "answer": _stub_answer(question, hits),
        "sources": [
            {"id": h["id"], "title": h["title"], "score": h["score"]} for h in hits
        ],
    }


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

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from answers import answer_from_context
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
    answer, mode = answer_from_context(question, hits)
    return {
        "question": question,
        "answer": answer,
        "mode": mode,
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

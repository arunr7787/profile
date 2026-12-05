from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from knowledge import load_chunks

ROOT = Path(__file__).resolve().parent

app = FastAPI()


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/api/chunks")
def chunks():
    items = load_chunks()
    return {"count": len(items), "chunks": items}


@app.get("/")
def home():
    return FileResponse(ROOT / "index.html")


app.mount("/css", StaticFiles(directory=ROOT / "css"), name="css")

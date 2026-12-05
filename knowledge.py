from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "data" / "profile.md"


def load_chunks():
    text = SOURCE.read_text(encoding="utf-8")
    chunks = []
    current_title = "Intro"
    current_lines = []

    def flush():
        body = "\n".join(current_lines).strip()
        if not body:
            return
        chunks.append(
            {
                "id": f"chunk-{len(chunks) + 1}",
                "title": current_title,
                "text": body,
            }
        )

    for line in text.splitlines():
        if line.startswith("## "):
            flush()
            current_title = line[3:].strip()
            current_lines = []
        elif line.startswith("# "):
            flush()
            current_title = line[2:].strip()
            current_lines = []
        else:
            current_lines.append(line)
    flush()
    return chunks

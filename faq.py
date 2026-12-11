"""Prepared answers and the scope rules for the site chat.

Order: unsafe → small talk → general topic → prepared answer → AI → not covered.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "data" / "faq.json").read_text(encoding="utf-8"))
ENTRIES = {e["id"]: e for e in DATA["entries"]}

GREETING = (
    "Hi, I'm Arun's profile assistant. Ask me about my experience, projects, "
    "skills or availability."
)
OUT_OF_SCOPE = (
    "I only answer questions about me and my experience. "
    "Try one of these instead."
)
GENERAL = (
    "I only answer questions about me and my experience, not general topics. "
    "I can tell you how I've used it, though."
)
NOT_COVERED = (
    "I don't have that detail here. Email me at arunr7787@gmail.com, "
    "or try one of these."
)

_SMALL_TALK = [
    (r"(hi|hello|hey|hallo|good (morning|afternoon|evening))( there| arun)?", GREETING),
    (r"how are you( doing)?", "Doing well, thanks. What would you like to know about my experience?"),
    (r"(thanks|thank you|danke)( so much| a lot| very much)?", "You're welcome. Anything else about my experience?"),
    (r"(bye|goodbye|see you)", "Thanks for stopping by. You can reach me at arunr7787@gmail.com."),
]

# Words that show the question is about Arun or Arun's work.
_PERSONAL = re.compile(
    r"\b(you|your|yours|yourself|u|ur|arun|he|his|him|candidate|"
    r"the (incident|migration|project|team|platform|trading))\b"
)
_POLITE = re.compile(r"^(so |and |ok |okay |also |please |(can|could|would|will) (you|u) (please )?)+")
_GENERAL = re.compile(
    r"^(explain|define|what is|what are|what's|whats|how does|how do|how to|how can|"
    r"why is|why do|why does|teach|write|generate|create|give me|tell me about|"
    r"describe|compare|help me|list)\b|\b(difference between|versus|vs)\b"
)
_OFF_TOPIC = re.compile(
    r"\b(weather|recipe|cooking|pizza|football|soccer|cricket|movie|poem|joke|"
    r"homework|stock tip|crypto price|election|president)\b"
)


def normalize(question: str) -> str:
    text = (question or "").lower().replace("k8s", "kubernetes").replace("’", "'")
    text = re.sub(r"[^a-z0-9+#/.' -]", " ", text)
    return " ".join(text.split()).strip(" .'")


def suggestions(ids: list[str]) -> list[str]:
    return [ENTRIES[i]["question"] for i in ids if i in ENTRIES]


def starters() -> list[str]:
    return suggestions(DATA["starters"])


def best_entry(text: str) -> Optional[dict]:
    """Entry whose patterns cover the most of the question."""
    best, best_score = None, 0
    for entry in DATA["entries"]:
        score = 0
        for pattern in entry["match"]:
            found = re.search(pattern, text)
            if found:
                score += len(found.group(0))
        if score > best_score:
            best, best_score = entry, score
    return best


def _reply(answer: str, mode: str, next_ids: list[str], reason: str = "") -> dict:
    return {
        "answer": answer,
        "mode": mode,
        "guardrail": reason,
        "suggestions": suggestions(next_ids) or starters(),
    }


def _from_entry(entry: dict) -> dict:
    reply = _reply(entry["answer"], "faq", entry.get("next") or [])
    reply["faq_id"] = entry["id"]
    return reply


def prepared_reply(question: str) -> Optional[dict]:
    """A reply without any model, or None when the AI should look at it."""
    text = normalize(question)
    for entry in DATA["entries"]:
        if text == normalize(entry["question"]):
            return _from_entry(entry)

    for pattern, answer in _SMALL_TALK:
        if re.fullmatch(pattern, text):
            return _reply(answer, "small_talk", [])

    if _OFF_TOPIC.search(text):
        return _reply(OUT_OF_SCOPE, "guarded", [], "off_topic")

    asked = _POLITE.sub("", text)
    personal = bool(_PERSONAL.search(asked))
    entry = best_entry(text)

    if not personal and _GENERAL.search(asked):
        return _reply(GENERAL if entry else OUT_OF_SCOPE, "guarded",
                      [entry["id"]] if entry else [], "general")

    # A short phrase like "AWS certifications" is read as a question about Arun.
    if not personal and (entry is None or len(text.split()) > 4):
        return _reply(OUT_OF_SCOPE, "guarded", [], "off_topic")

    if entry:
        return _from_entry(entry)
    return None


def not_covered() -> dict:
    return _reply(NOT_COVERED, "unknown", [])

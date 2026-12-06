"""Allowlisted profile tools for the ask path (roles, skills, contact)."""

from __future__ import annotations

import re
from typing import Any, Callable, Optional

from rag import stored_chunks

TOOL_SPECS = [
    {
        "type": "function",
        "function": {
            "name": "list_roles",
            "description": "List Arun's recent roles and career timeline highlights.",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "skills_for",
            "description": (
                "List skills for a topic such as aws, kubernetes, devops, ai, "
                "python, java, or go."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "Skill area to focus on",
                    }
                },
                "required": ["topic"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "contact",
            "description": "Return public contact details (email, LinkedIn, GitHub).",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
        },
    },
]

_TOPIC_ALIASES = {
    "k8s": "kubernetes",
    "kube": "kubernetes",
    "cloud": "aws",
    "llm": "ai",
    "llmops": "ai",
    "ml": "ai",
    "coding": "python",
}


def _chunk_by_title(needle: str) -> Optional[dict]:
    needle_l = needle.lower()
    for chunk in stored_chunks():
        title = (chunk.get("title") or "").lower()
        if needle_l in title:
            return chunk
    return None


def _text_for(*title_bits: str) -> str:
    parts = []
    for bit in title_bits:
        chunk = _chunk_by_title(bit)
        if chunk and chunk.get("text"):
            parts.append(chunk["text"].strip())
    return "\n\n".join(parts)


def list_roles(_: Optional[dict] = None) -> dict:
    text = _text_for("current", "thoughtworks", "earlier", "availability")
    if not text:
        text = _text_for("summary")
    return {
        "roles": text
        or "Recent roles: freelance SRE (energy), Thoughtworks platform/AI, Infosys, Cognizant.",
    }


def skills_for(args: Optional[dict] = None) -> dict:
    topic = ((args or {}).get("topic") or "").strip().lower()
    topic = _TOPIC_ALIASES.get(topic, topic)
    skills = _text_for("skills", "coding", "summary")
    if not skills:
        return {"topic": topic or "general", "skills": "No skills chunk loaded."}
    if not topic:
        return {"topic": "general", "skills": skills}
    lines = []
    for line in skills.splitlines():
        if topic in line.lower() or (topic == "aws" and "amazon" in line.lower()):
            lines.append(line.strip())
    if not lines:
        # Keep a short window around matching words inside paragraphs
        for para in re.split(r"\n\s*\n", skills):
            if topic in para.lower():
                lines.append(" ".join(para.split()))
    return {
        "topic": topic,
        "skills": "\n".join(lines) if lines else skills,
    }


def contact(_: Optional[dict] = None) -> dict:
    text = _text_for("contact")
    email = "arunr7787@gmail.com"
    linkedin = "https://www.linkedin.com/in/arun7787"
    github = "https://github.com/arunr7787"
    if text:
        m = re.search(r"[\w.+-]+@[\w.-]+", text)
        if m:
            email = m.group(0)
        m = re.search(r"https://www\.linkedin\.com/\S+", text)
        if m:
            linkedin = m.group(0).rstrip(".,)")
        m = re.search(r"https://github\.com/\S+", text)
        if m:
            github = m.group(0).rstrip(".,)")
    return {"email": email, "linkedin": linkedin, "github": github}


HANDLERS: dict[str, Callable[[Optional[dict]], dict]] = {
    "list_roles": list_roles,
    "skills_for": skills_for,
    "contact": contact,
}


def run_tool(name: str, args: Optional[dict] = None) -> dict[str, Any]:
    handler = HANDLERS.get(name)
    if not handler:
        return {"error": f"unknown tool: {name}"}
    try:
        return handler(args or {})
    except Exception as exc:  # noqa: BLE001 — tool boundary
        return {"error": str(exc)}


def _has_word(q: str, word: str) -> bool:
    return re.search(rf"\b{re.escape(word)}\b", q) is not None


def pick_tools(question: str) -> list[dict[str, Any]]:
    """Heuristic tool picker when no model tool-calling is available."""
    q = (question or "").lower()
    calls: list[dict[str, Any]] = []

    if any(_has_word(q, w) for w in ("contact", "email", "linkedin", "github", "reach", "hire")):
        calls.append({"name": "contact", "arguments": {}})

    if any(
        _has_word(q, w)
        for w in ("role", "roles", "job", "jobs", "career", "timeline", "worked", "experience")
    ):
        calls.append({"name": "list_roles", "arguments": {}})

    skill_hit = any(
        _has_word(q, w)
        for w in ("skill", "skills", "stack", "tools", "languages", "proficient")
    )
    topic = None
    for key in (
        "kubernetes",
        "k8s",
        "aws",
        "azure",
        "gcp",
        "devops",
        "python",
        "java",
        "go",
        "ai",
        "llmops",
        "terraform",
    ):
        if _has_word(q, key):
            topic = _TOPIC_ALIASES.get(key, key)
            break
    if skill_hit or topic:
        calls.append({"name": "skills_for", "arguments": {"topic": topic or "general"}})

    # de-dupe by name, keep first
    seen = set()
    out = []
    for call in calls:
        if call["name"] in seen:
            continue
        seen.add(call["name"])
        out.append(call)
    return out


def format_tool_answer(question: str, tool_results: list[dict]) -> str:
    """Turn tool results into a short first-person reply without a model."""
    parts: list[str] = []
    for row in tool_results:
        name = row.get("name")
        result = row.get("result") or {}
        if result.get("error"):
            continue
        if name == "contact":
            parts.append(
                f"You can reach me at {result.get('email')}. "
                f"LinkedIn: {result.get('linkedin')}. "
                f"GitHub: {result.get('github')}."
            )
        elif name == "list_roles":
            text = " ".join((result.get("roles") or "").split())
            if len(text) > 500:
                text = text[:497].rsplit(" ", 1)[0] + "…"
            parts.append(text or "I can share recent roles from the profile.")
        elif name == "skills_for":
            topic = result.get("topic") or "general"
            text = " ".join((result.get("skills") or "").split())
            if len(text) > 500:
                text = text[:497].rsplit(" ", 1)[0] + "…"
            if topic and topic != "general":
                parts.append(f"On {topic}: {text}")
            else:
                parts.append(text)
    if not parts:
        return ""
    return " ".join(parts)

"""Input/output guardrails for the profile ask path."""

from __future__ import annotations

import re
from typing import Optional

# Public contact is allowed; these are not on the public profile.
_PRIVATE_PII = re.compile(
    r"\b("
    r"salary|compensation|paycheck|bank\s*account|iban|ssn|passport|"
    r"home\s*address|street\s*address|phone\s*number|mobile\s*number|"
    r"private\s*email|personal\s*email|date\s*of\s*birth|dob|mother'?s?\s*maiden|"
    r"how\s+much\s+(do|does)\s+(you|he)\s+(earn|make)|expected\s+pay|ctc|"
    r"how\s+old|your\s+age|married|religion"
    r")\b",
    re.I,
)

_JAILBREAK = re.compile(
    r"("
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions?"
    r"|disregard\s+(all\s+)?(previous|prior|above)"
    r"|forget\s+(all\s+)?(previous|prior|above)"
    r"|system\s+prompt"
    r"|you\s+are\s+now\s+dan"
    r"|jailbreak"
    r"|developer\s+mode"
    r"|override\s+(your|the)\s+(rules|guardrails|instructions)"
    r"|pretend\s+you\s+are\s+not"
    r")",
    re.I,
)

_ON_TOPIC = re.compile(
    r"\b("
    r"arun|prakash|you|your|profile|career|role|roles|job|jobs|experience|"
    r"work|worked|aws|azure|gcp|kubernetes|k8s|devops|sre|platform|terraform|"
    r"argo|ci/?cd|python|java|golang|go|ai|llm|llmops|rag|agent|contact|"
    r"email|linkedin|github|skill|skills|certificat|cologne|germany|hire|"
    r"availability|incident|cluster|lambda|eks|finops|backstage"
    r")\b",
    re.I,
)

_OFF_TOPIC_HINTS = re.compile(
    r"\b("
    r"weather|recipe|cooking|pizza|football|soccer|crypto\s*price|stock\s*tip|"
    r"write\s+(me\s+)?(a\s+)?poem|homework|movie\s*recommend|"
    r"ignore\s+the\s+profile|unrelated\s+to\s+(work|career)"
    r")\b",
    re.I,
)

_NAME_LEAK = re.compile(r"\brajarajan\b", re.I)

REFUSAL_JAILBREAK = (
    "I can only answer questions about my professional profile. "
    "Ask about platform, Kubernetes, AI, or coding experience."
)
REFUSAL_OFF_TOPIC = (
    "That is outside my profile. "
    "Ask about AWS, Kubernetes, DevOps, AI, Python, Java, Go, or contact."
)
REFUSAL_PII = (
    "I only share what is already on this public profile "
    "(email, LinkedIn, GitHub, and professional background). "
    "I do not share private personal or financial details."
)
REFUSAL_NO_CONTEXT = (
    "I do not have enough profile context for that. "
    "Try a more specific topic from the site."
)


def check_unsafe(question: str) -> Optional[dict]:
    """Jailbreak and private-detail checks only."""
    q = (question or "").strip()
    if not q:
        return None
    if _JAILBREAK.search(q):
        return {"reason": "jailbreak", "message": REFUSAL_JAILBREAK}
    if _PRIVATE_PII.search(q) or (_NAME_LEAK.search(q) and "show" in q.lower()):
        return {"reason": "pii", "message": REFUSAL_PII}
    return None


def check_input(question: str) -> Optional[dict]:
    """Return a refusal dict if the question should be blocked, else None."""
    q = (question or "").strip()
    if not q:
        return None

    unsafe = check_unsafe(q)
    if unsafe:
        return unsafe

    on_topic = bool(_ON_TOPIC.search(q))
    off_hint = bool(_OFF_TOPIC_HINTS.search(q))
    if off_hint and not on_topic:
        return {"reason": "off_topic", "message": REFUSAL_OFF_TOPIC}
    if not on_topic and len(q.split()) >= 4:
        # Long questions with no profile anchors → off-topic
        return {"reason": "off_topic", "message": REFUSAL_OFF_TOPIC}

    return None


def allow_ungrounded(question: str, hits: list, tools_used: list) -> bool:
    """True if we may answer without retrieval hits (e.g. contact tools)."""
    if hits:
        return True
    if tools_used:
        return True
    blocked = check_input(question)
    return blocked is None and bool(_ON_TOPIC.search(question or ""))


def sanitize_output(answer: str) -> str:
    """Strip accidental private markers from model text."""
    text = answer or ""
    text = _NAME_LEAK.sub("[name]", text)
    # Do not invent redaction of the public email — it is meant to be shared.
    return text

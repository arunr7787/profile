#!/usr/bin/env python3
"""Local smoke + UI checks for the profile app."""

from __future__ import annotations

import http.client
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from app import app

LIVE_URL = "http://127.0.0.1:8899"

PAGES = ("/", "/platform", "/ai-infra", "/reliability", "/about")


def check_shared(html: str, errors: list, prefix: str = "") -> None:
    p = f"{prefix}: " if prefix else ""
    for needle in (
        "Arun Prakash",
        "Platform",
        "AI infra",
        "Reliability",
        "About",
        'href="css/style.css"',
        "mailto:arunr7787@gmail.com",
        "fonts.bunny.net",
        "hanken-grotesk",
        'href="/platform"',
        'href="/ai-infra"',
        'href="/reliability"',
        'href="/about"',
    ):
        if needle not in html:
            errors.append(f"{p}missing {needle}")
    if "Rajarajan" in html:
        errors.append(f"{p}display still includes Rajarajan")
    if 'id="featured"' in html:
        errors.append(f"{p}featured section should be removed")


def check_home(html: str, errors: list, prefix: str = "") -> None:
    p = f"{prefix}: " if prefix else ""
    check_shared(html, errors, prefix)
    for needle in (
        'id="top"',
        'id="availability"',
        "200+",
        "permanent residency",
        "~$1M",
        "Karpenter",
        "DGX",
        "B100",
        "github.com/arunr7787",
        "Open to roles",
    ):
        if needle not in html:
            errors.append(f"{p}home missing {needle}")


def check_platform(html: str, errors: list, prefix: str = "") -> None:
    p = f"{prefix}: " if prefix else ""
    check_shared(html, errors, prefix)
    for needle in (
        "~$1M / yr",
        "Thoughtworks",
        "EKS",
        "Backstage",
        "Argo CD",
        "Zero-downtime",
        "Route53",
        "vcluster",
        "nine years",
        "Infosys",
        "Azure",
        "AKS",
        "GCP",
        "GKE",
        "Cloud Run",
        "AI Foundry",
        "$50M",
    ):
        if needle not in html:
            errors.append(f"{p}platform missing {needle}")


def check_ai(html: str, errors: list, prefix: str = "") -> None:
    p = f"{prefix}: " if prefix else ""
    check_shared(html, errors, prefix)
    for needle in (
        "DGX",
        "B100",
        "RAG",
        "Bedrock",
        "FastAPI",
        "Agentic coding",
        "Claude Code",
        "Cursor",
        "Grok",
        "local LLMs",
        "MCP",
        "LangGraph",
        "Langfuse",
        "pgvector",
        "mobile",
        "production interfaces",
    ):
        if needle not in html:
            errors.append(f"{p}ai-infra missing {needle}")


def check_reliability(html: str, errors: list, prefix: str = "") -> None:
    p = f"{prefix}: " if prefix else ""
    check_shared(html, errors, prefix)
    for needle in (
        "200 Kubernetes clusters",
        "power loss",
        "etcd",
        "incident commander",
        "data centre",
    ):
        if needle not in html:
            errors.append(f"{p}reliability missing {needle}")


def check_about(html: str, errors: list, prefix: str = "") -> None:
    p = f"{prefix}: " if prefix else ""
    check_shared(html, errors, prefix)
    for needle in (
        "Python",
        "Go",
        "Java",
        "linkedin.com/in/arun7787",
        "github.com/arunr7787",
        'id="contact"',
        "AWS DevOps Professional",
        "Permanent residency",
        "How I work",
    ):
        if needle not in html:
            errors.append(f"{p}about missing {needle}")


PAGE_CHECKS = {
    "/": check_home,
    "/platform": check_platform,
    "/ai-infra": check_ai,
    "/reliability": check_reliability,
    "/about": check_about,
}


def check_css(css: str, errors: list, prefix: str = "") -> None:
    p = f"{prefix}: " if prefix else ""
    for needle in (
        "--bg:",
        "--accent:",
        "--font:",
        ".hero",
        ".bento",
        ".job",
        ".page",
        ".proof-strip",
        ".fit-panel",
        ".contact-block",
        "nav a.active",
        "header",
        "@media",
        "position: sticky",
        "@keyframes fade-up",
    ):
        if needle not in css:
            errors.append(f"{p}css missing {needle}")
    if css.count("#") > 0 and "purple" in css.lower() and "--purple:" in css:
        errors.append(f"{p}old strong purple tokens still present")


def http_get(base: str, path: str):
    u = urlparse(base)
    conn = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=5)
    conn.request("GET", path)
    resp = conn.getresponse()
    body = resp.read()
    ctype = resp.getheader("content-type", "")
    status = resp.status
    conn.close()
    return status, body, ctype


def check_live(base: str, errors: list) -> None:
    try:
        status, body, ctype = http_get(base, "/health")
    except OSError as e:
        errors.append(f"live: cannot reach {base} ({e})")
        return

    if status != 200:
        errors.append(f"live /health -> {status}")
    else:
        text = body.decode("utf-8", errors="replace")
        if '"ok": true' not in text and '"ok":true' not in text:
            errors.append(f"live /health body {text}")

    for path, checker in PAGE_CHECKS.items():
        status, body, ctype = http_get(base, path)
        if status != 200:
            errors.append(f"live GET {path} -> {status}")
        else:
            if "text/html" not in ctype:
                errors.append(f"live {path} content-type {ctype}")
            checker(body.decode("utf-8", errors="replace"), errors, f"live {path}")

    status, body, ctype = http_get(base, "/css/style.css")
    if status != 200:
        errors.append(f"live GET /css/style.css -> {status}")
    else:
        if "text/css" not in ctype and "css" not in ctype:
            errors.append(f"live css content-type {ctype}")
        check_css(body.decode("utf-8", errors="replace"), errors, "live")

    status, body, ctype = http_get(base, "/api/chunks")
    if status != 200:
        errors.append(f"live /api/chunks -> {status}")
    else:
        text = body.decode("utf-8", errors="replace")
        if '"count"' not in text or "Summary" not in text:
            errors.append("live /api/chunks missing expected fields")
        if "etcd" not in text and "power" not in text:
            errors.append("live /api/chunks missing incident content")


def check_app(errors: list) -> None:
    client = TestClient(app)

    r = client.get("/health")
    if r.status_code != 200 or r.json() != {"ok": True}:
        errors.append(f"/health -> {r.status_code} {r.text}")

    for path, checker in PAGE_CHECKS.items():
        r = client.get(path)
        if r.status_code != 200:
            errors.append(f"GET {path} -> {r.status_code}")
        else:
            if "text/html" not in r.headers.get("content-type", ""):
                errors.append(f"{path} content-type {r.headers.get('content-type')}")
            checker(r.text, errors, path)

    r = client.get("/css/style.css")
    if r.status_code != 200:
        errors.append(f"GET /css/style.css -> {r.status_code}")
    else:
        check_css(r.text, errors)

    r = client.get("/no-such-page-xyz")
    if r.status_code != 404:
        errors.append(f"missing page -> {r.status_code}, want 404")

    r = client.get("/api/chunks")
    if r.status_code != 200:
        errors.append(f"/api/chunks -> {r.status_code}")
    else:
        data = r.json()
        if data.get("count", 0) < 3:
            errors.append(f"/api/chunks count {data.get('count')}")
        titles = {c.get("title") for c in data.get("chunks", [])}
        for want in (
            "Summary",
            "Skills",
            "Contact",
            "AI infrastructure",
            "Agentic engineering",
            "Reliability and incidents",
            "Availability",
            "AWS high-profile delivery",
            "Azure and GCP",
        ):
            if want not in titles:
                errors.append(f"/api/chunks missing title {want}")
        joined = " ".join(c.get("text", "") for c in data.get("chunks", []))
        if "arunr7787@gmail.com" not in joined or "Kubernetes" not in joined:
            errors.append("/api/chunks missing profile content")
        if "etcd" not in joined or "200" not in joined:
            errors.append("/api/chunks missing incident depth")
        if "Python" not in joined or "Go" not in joined or "Java" not in joined:
            errors.append("/api/chunks missing language depth")
        if "permanent residency" not in joined.lower():
            errors.append("/api/chunks missing residency signal")
        if "Karpenter" not in joined or "$1M" not in joined:
            errors.append("/api/chunks missing FinOps proof")
        if "Claude Code" not in joined or "local LLMs" not in joined:
            errors.append("/api/chunks missing agentic engineering depth")
        if "LangGraph" not in joined or "MCP" not in joined:
            errors.append("/api/chunks missing agent stack detail")
        if "nine years" not in joined.lower() and "9 years" not in joined.lower():
            errors.append("/api/chunks missing AWS tenure")
        if "AKS" not in joined or "GKE" not in joined:
            errors.append("/api/chunks missing Azure/GCP detail")


def main() -> int:
    live = "--live" in sys.argv or "--live-only" in sys.argv
    live_only = "--live-only" in sys.argv
    errors: list[str] = []

    if not live_only:
        check_app(errors)
    if live or live_only:
        check_live(LIVE_URL, errors)

    if errors:
        print("FAIL")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("OK  smoke checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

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


def check_html(html: str, errors: list, prefix: str = "") -> None:
    p = f"{prefix}: " if prefix else ""
    for needle in (
        "Arun Prakash",
        "Platform",
        "DevOps",
        "AI infra",
        "Kubernetes",
        "AWS",
        "RAG",
        "DGX",
        "B100",
        "clusters",
        'href="css/style.css"',
        'id="focus"',
        'id="work"',
        'id="infra"',
        'id="skills"',
        'id="contact"',
        'id="top"',
        "mailto:arunr7787@gmail.com",
        "linkedin.com/in/arun7787",
        "fonts.bunny.net",
        "hanken-grotesk",
        "Thoughtworks",
    ):
        if needle not in html:
            errors.append(f"{p}index missing {needle}")
    if "Rajarajan" in html:
        errors.append(f"{p}display still includes Rajarajan")
    if 'id="featured"' in html:
        errors.append(f"{p}featured section should be removed")

    for href, section in (
        ('href="#focus"', 'id="focus"'),
        ('href="#work"', 'id="work"'),
        ('href="#infra"', 'id="infra"'),
        ('href="#skills"', 'id="skills"'),
        ('href="#contact"', 'id="contact"'),
        ('href="#top"', 'id="top"'),
    ):
        if href not in html:
            errors.append(f"{p}nav missing {href}")
        elif section not in html:
            errors.append(f"{p}nav {href} has no matching {section}")


def check_css(css: str, errors: list, prefix: str = "") -> None:
    p = f"{prefix}: " if prefix else ""
    for needle in (
        "--bg:",
        "--accent:",
        "--font:",
        ".hero",
        ".bento",
        ".job",
        ".contact",
        "header",
        "@media",
        "position: sticky",
        "@keyframes fade-up",
    ):
        if needle not in css:
            errors.append(f"{p}css missing {needle}")
    # keep purple as a light touch, not a purple theme flood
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

    status, body, ctype = http_get(base, "/")
    if status != 200:
        errors.append(f"live GET / -> {status}")
    else:
        if "text/html" not in ctype:
            errors.append(f"live / content-type {ctype}")
        check_html(body.decode("utf-8", errors="replace"), errors, "live")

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


def check_app(errors: list) -> None:
    client = TestClient(app)

    r = client.get("/health")
    if r.status_code != 200 or r.json() != {"ok": True}:
        errors.append(f"/health -> {r.status_code} {r.text}")

    r = client.get("/")
    if r.status_code != 200:
        errors.append(f"GET / -> {r.status_code}")
    else:
        if "text/html" not in r.headers.get("content-type", ""):
            errors.append(f"/ content-type {r.headers.get('content-type')}")
        check_html(r.text, errors)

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
        for want in ("Summary", "Skills", "Contact", "AI infrastructure"):
            if want not in titles:
                errors.append(f"/api/chunks missing title {want}")
        joined = " ".join(c.get("text", "") for c in data.get("chunks", []))
        if "arunr7787@gmail.com" not in joined or "Kubernetes" not in joined:
            errors.append("/api/chunks missing profile content")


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

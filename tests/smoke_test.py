#!/usr/bin/env python3
"""Local smoke checks for the profile app."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from app import app


def main() -> int:
    errors = []
    client = TestClient(app)

    r = client.get("/health")
    if r.status_code != 200 or r.json() != {"ok": True}:
        errors.append(f"/health -> {r.status_code} {r.text}")

    r = client.get("/")
    if r.status_code != 200:
        errors.append(f"GET / -> {r.status_code}")
    html = r.text

    for needle in (
        "Arun Prakash Rajarajan",
        'href="css/style.css"',
        'id="work"',
        'id="skills"',
        'id="contact"',
        "mailto:arunr7787@gmail.com",
    ):
        if needle not in html:
            errors.append(f"index missing: {needle}")

    for href, section in (
        ('href="#work"', 'id="work"'),
        ('href="#skills"', 'id="skills"'),
        ('href="#contact"', 'id="contact"'),
        ('href="#top"', 'id="top"'),
    ):
        if href not in html:
            errors.append(f"nav missing {href}")
        elif section not in html:
            errors.append(f"nav {href} has no matching {section}")

    r = client.get("/css/style.css")
    if r.status_code != 200:
        errors.append(f"GET /css/style.css -> {r.status_code}")
    css = r.text
    for needle in ("--bg:", "--accent:", ".job", "@media"):
        if needle not in css:
            errors.append(f"css missing: {needle}")

    r = client.get("/no-such-page-xyz")
    if r.status_code != 404:
        errors.append(f"missing page -> {r.status_code}, want 404")

    if errors:
        print("FAIL")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("OK  smoke checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

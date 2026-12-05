#!/usr/bin/env python3
"""Local smoke checks for the profile site."""

from __future__ import annotations

import http.client
import http.server
import socketserver
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, format, *args):
        return


def start_server():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def get(port: int, path: str):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    conn.request("GET", path)
    resp = conn.getresponse()
    body = resp.read()
    conn.close()
    return resp.status, body


def main() -> int:
    errors = []
    httpd, port = start_server()

    try:
        status, body = get(port, "/")
        if status != 200:
            errors.append(f"GET / -> {status}, want 200")
        html = body.decode("utf-8", errors="replace")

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

        status, body = get(port, "/css/style.css")
        if status != 200:
            errors.append(f"GET /css/style.css -> {status}, want 200")
        css = body.decode("utf-8", errors="replace")
        for needle in ("--bg:", "--accent:", ".job", "@media"):
            if needle not in css:
                errors.append(f"css missing: {needle}")

        status, _ = get(port, "/no-such-page-xyz")
        if status != 404:
            errors.append(f"missing page -> {status}, want 404")

    finally:
        httpd.shutdown()
        httpd.server_close()

    if errors:
        print("FAIL")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("OK  smoke checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

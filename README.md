# Profile

Personal site. Static HTML and CSS, no build step.

Open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server 8080
```

Then go to http://localhost:8080.

## Checks

```bash
python3 tests/smoke_test.py
```

Starts a short-lived local server and checks the home page, stylesheet, and a few content markers.

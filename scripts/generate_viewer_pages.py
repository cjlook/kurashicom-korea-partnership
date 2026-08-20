#!/usr/bin/env python3
"""Generate viewer pages with per-slide URLs."""

import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
WEB = ROOT / "web"
CONTENT = ROOT / "content" / "decks-en.json"

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Kurashicom Partnership — {n} / {total}</title>
  <link rel="stylesheet" href="../viewer.css" />
</head>
<body class="lang-en">
  <header class="toolbar toolbar-pager">
    <button type="button" id="prev" aria-label="Previous slide">←</button>
    <span id="counter">{n} / {total}</span>
    <button type="button" id="next" aria-label="Next slide">→</button>
  </header>
  <main class="stage">
    <div class="frame-wrap" id="frame-wrap"><iframe id="slide" title="Slide"></iframe></div>
  </main>
  <script>window.DECK_PAGE = {n}; window.DECK_TOTAL = {total};</script>
  <script src="../viewer.js"></script>
</body>
</html>
"""


def main():
    total = len(json.loads(CONTENT.read_text(encoding="utf-8")))
    for d in WEB.iterdir():
        if d.is_dir() and d.name.isdigit() and int(d.name) > total:
            generated_page = d / "index.html"
            if generated_page.exists():
                generated_page.unlink()
            if not any(d.iterdir()):
                d.rmdir()
    for n in range(1, total + 1):
        d = WEB / str(n)
        d.mkdir(parents=True, exist_ok=True)
        html = TEMPLATE.replace("<motion></motion>", '<div class="frame-wrap" id="frame-wrap"><iframe id="slide" title="Slide"></iframe></div>')
        (d / "index.html").write_text(html.format(n=n, total=total), encoding="utf-8")
    print(f"Wrote viewer pages /1/ … /{total}/")


if __name__ == "__main__":
    main()

# Agent playbook — Scriptorium (BCU Lausanne)

Search and harvest Vaud newspaper pages from [https://www.scriptorium.ch/](https://www.scriptorium.ch/). No login is required for search, highlight crops, or DeepZoom tiles.

CLI: [`scripts/scriptorium_search.py`](../../scripts/scriptorium_search.py)

## Commands

```bash
.venv/bin/python scripts/scriptorium_search.py search "Marc Stump" --year 1903
.venv/bin/python scripts/scriptorium_search.py highlight 316394 "Marc Stump" -o /tmp/scriptorium-hl
.venv/bin/python scripts/scriptorium_search.py pages 316394
.venv/bin/python scripts/scriptorium_search.py stitch 316394 --page 2 -o media/docs/yverdon/le-peuple-1903-04-18-p2.jpg
```

## Search notes

- Full-text field is `##scontent` on `POST /api/browse`.
- The browse API currently returns **10** documents per page. `--year` walks date-sorted results until the year is passed.
- A bare surname such as `Stump` returns thousands of hits. Prefer a full name or a name plus year.
- Highlight crops show the OCR hit. Read the facsimile; do not treat the crop as the whole notice.

## Filing

Page images go to `media/docs/…` or `sources/corpus/<slug>/images/`. Cite the corpus bundle from people pages. Do not put live Scriptorium URLs on `people/`, `topics/`, or `stories/` pages.

Worked example: [1903 *Le Peuple* death list](../../sources/corpus/1903-le-peuple-marc-stump-death-list/reference.md).

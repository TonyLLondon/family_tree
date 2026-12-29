---
slug: originals-retention
status: approved
---

# Keeping original files

What to keep depends on what the source is.

| Source | Keep | Do not keep |
|---|---|---|
| **Authored or published work** (book, article, journal, report, thesis, chart, personal document) | The whole original file, usually a PDF | |
| **Record register or series** (parish and civil registers, census and passenger volumes, directories) | The page image that holds the entry, the cropped entry, and the archive reference | The whole volume |

- Whole register volumes are a download cache. Delete them once the needed pages are saved.
- Never delete the only copy of an authored work.
- PDFs stay on this machine and are not added to git. Record each file's `sha256` in `source.yaml` so a missing or changed file is detected.
- A missing original is an error to fix: `scripts/check_vault.py` lists them.

Related: [page-capture-sufficient.md](page-capture-sufficient.md).

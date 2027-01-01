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

- **Family papers, diaries and albums:** keep the full set of raw scans in the vault for the long term, under `media/originals/<person>/`, or `media/originals/<topic>/` for research downloads. That folder is on this machine only, so the scans do not bloat git. Copy a page to `media/docs/` only when a page on the site cites it, and [shrink the copy](site-image-copies.md).
- `manual/` is a temporary inbox and should be empty. Move a batch of originals to `media/originals/` before clearing it; never delete raw files.
- List local-only originals with their `sha256` in the corpus bundle that transcribes them.
- Whole register volumes are a download cache. Delete them once the needed pages are saved.
- Never delete the only copy of an authored work.
- PDFs stay on this machine and are not added to git. Record each file's `sha256` in `source.yaml` so a missing or changed file is detected.
- A missing original is an error to fix: `scripts/check_vault.py` lists them.

Related: [page-capture-sufficient.md](page-capture-sufficient.md).

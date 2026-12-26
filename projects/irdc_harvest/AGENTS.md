# Agent playbook — `projects/irdc_harvest/`

Harvest authenticated IRDC press data for **Étienne Stump / اشتمپ** research.

## Workflow

1. **browser-fleet** healthy per [research/browser-fleet.md](../../research/browser-fleet.md) (`fleet_doctor`); **`family-tree`** profile logged into [archive.irdc.ir](https://archive.irdc.ir/).
2. `runner/irdc_search.py token-mint --acquire --check` (fleet relay — **no** Keychain / pycookiecheat)
3. `search -q اشتمپ --all-pages` — refresh the hit list vs the public index in `sources/corpus/irdc-eshtomp-press-search-2026/reference.md`.
4. `batch-priority` or `record --id …` for estate notices (**17150**), Irene Margaret Doré gazette lines, 1304 boundaries, Mahmoudieh 1329.
5. Read `runner/out/<recordId>/ocr/*.txt` and JPEGs; write human transcriptions into corpus bundles (do not treat OCR as published text without review).

## Outputs

- `runner/out/` — JSON, images, raw OCR (gitignored).
- Canonical vault: `sources/corpus/irdc-eshtomp-press-search-2026/` or per-record subfolders when a harvest is large enough to warrant its own bundle.

## Do not commit

Session lease files, cookie headers, passwords, or full `runner/out/` trees.
# Agent playbook — `projects/irdc_harvest/`

Harvest authenticated IRDC press data for **Étienne Stump / اشتمپ** research.

Site: [https://archive.irdc.ir/](https://archive.irdc.ir/)

**Policy:** [`policies/irdc-session-harvest.md`](../../policies/irdc-session-harvest.md)

## Workflow

1. **browser-fleet** healthy per [research/browser-fleet.md](../../research/browser-fleet.md) (`fleet_doctor`). Profile **`irdc`**, its own so it can run beside NLI and other browser jobs.
2. Credentials live in repo `.env` as `IRDC_USERNAME` / `IRDC_PASSWORD`. Never print or commit them.
3. `.venv/bin/python scripts/irdc_search.py login --check` — acquires a fleet lease, signs in if needed, writes `runner/.irdc_lease`.
The archive’s issues begin at **1300 Š. (1921)**, so it cannot answer questions about earlier years. `search --oldest-first` sorts by issue date.
4. `search -q اشتمپ --all-pages` — refresh the hit list vs the public index in `sources/corpus/irdc-eshtomp-press-search-2026/reference.md`.
5. `batch-priority` or `record --id …` for estate notices (**17150**), Irene Margaret Doré gazette lines, 1304 boundaries, Mahmoudieh 1329.
6. Read `runner/out/<recordId>/ocr/*.txt` and JPEGs; write human transcriptions into corpus bundles (do not treat OCR as published text without review).

Fleet calls go through `mcpbundles local call browser-fleet`. Port 9477 is optional and often down in embedded mode.

## Outputs

- `runner/out/` — JSON, images, raw OCR (gitignored).
- Canonical vault: `sources/corpus/irdc-eshtomp-press-search-2026/` or per-record subfolders when a harvest is large enough to warrant its own bundle.

## Do not commit

Session lease files, cookie headers, passwords, or full `runner/out/` trees.

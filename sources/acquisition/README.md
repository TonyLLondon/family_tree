# Acquisition queue

**Map:** [index.md](index.md) — start there. This file is the **field reference** for [`queue.yaml`](queue.yaml).

Hand-maintained list of **outstanding** sources (`open`, `partial`, `blocked` only). Remove rows when ingested or dropped; do not archive `closed` rows in this file. **Do not list held corpus here** — see [`../master-source-list.md`](../master-source-list.md) and `sources/corpus/`.

Narrative playbooks stay in [`../wishlist/`](../wishlist/). Add a row when you commit to tracking a named source; link with `legacy_ref`.

**Policy:** [policies/acquisition-queue.md](../../policies/acquisition-queue.md) · **Live views:** `.venv/bin/python scripts/acquisition_queue_report.py` · P1 table retired: [research/acquisition-frontier.md](../../research/acquisition-frontier.md)

## Row fields

| Field | Purpose |
|-------|---------|
| `id` | Stable slug. |
| `title` | Human label. |
| `status` | `open` · `partial` · `held` · `blocked` · `closed` |
| `priority` | Optional `P0`–`P3`. |
| `corpus_slug` | Bundle under `sources/corpus/` when you know the target. |
| `legacy_ref` | Repo-relative wishlist or research path. |
| `signals.requires_pdf` | Whole-work target: stays `partial` until bundle has a canonical PDF. Omit for excerpt-only targets — page PNG + transcript suffices ([page-capture-sufficient](../../policies/page-capture-sufficient.md)). |
| `signals.media_globs` | Repo-relative globs (e.g. Tehran gazette PDFs in `media/`). |
| `blocked_reason` / `closed_reason` | Why not pursuing. Name **agent** paths (IA, catalog, `fs_search` index) vs **playbook** paths (`sources/wishlist/british-library.md`, `familysearch-centre.md`); do not phrase as user errands — [agent-next-steps](../../policies/agent-next-steps.md). |
| `access` | Optional map: **`repository`** (`tna`, `bl`, `familysearch`, `dazd`, `lse`, …), **`site`** (e.g. `Kew`, `St Pancras`, `Boston Spa`, `FamilySearch Centre`, `Zadar`), **`catalogue_id`** (BL Alma id), **`practical`** (one line: realistic for a normal visit?). Registries: [research/tna-kew-holds-2026.md](../../research/tna-kew-holds-2026.md), [research/bl-catalogue-holds-2026.md](../../research/bl-catalogue-holds-2026.md). |

## Upkeep

1. Edit `queue.yaml` directly (do not auto-generate from wishlist headings).
2. After ingest, set `corpus_slug` and `status: partial` or `closed`, or delete the row when the target is fully satisfied.
3. Agents verify `corpus_slug` / PDF / globs by **reading the repo** — see policy **Agent verification**.

## Quick views

```bash
.venv/bin/python scripts/acquisition_queue_report.py
.venv/bin/python scripts/acquisition_queue_report.py --priority P1
.venv/bin/python scripts/acquisition_queue_report.py --repository tna
```

Ad-hoc `rg` still works. The report does not verify corpus paths.
# Acquisition queue

Hand-maintained list of **outstanding** sources to obtain, finish, block, or close. **Do not list held corpus here** — see [`../master-source-list.md`](../master-source-list.md) and `sources/corpus/`.

Narrative playbooks stay in [`../wishlist/`](../wishlist/). Add a row when you commit to tracking a named source; link with `legacy_ref`.

**Policy:** [policies/acquisition-queue.md](../../policies/acquisition-queue.md)

## Row fields

| Field | Purpose |
|-------|---------|
| `id` | Stable slug. |
| `title` | Human label. |
| `status` | `open` · `partial` · `held` · `blocked` · `closed` |
| `priority` | Optional `P0`–`P3`. |
| `corpus_slug` | Bundle under `sources/corpus/` when you know the target. |
| `legacy_ref` | Repo-relative wishlist or research path. |
| `signals.requires_pdf` | Item stays `partial` until bundle has a canonical PDF. |
| `signals.media_globs` | Repo-relative globs (e.g. Tehran gazette PDFs in `media/`). |
| `blocked_reason` / `closed_reason` | Why not pursuing. Name **agent** paths (IA, catalog, `fs_search` index) vs **playbook** paths (`sources/wishlist/british-library.md`, `familysearch-centre.md`); do not phrase as user errands — [agent-next-steps](../../policies/agent-next-steps.md). |

Optional after a check: `computed_status`, `last_checked`, `check_notes` (informational only).

## Commands

```bash
# Summary: manual counts + optional drift vs corpus_slug
.venv/bin/python scripts/acquisition_queue_check.py

# Open / partial / blocked rows, priorities first
.venv/bin/python scripts/acquisition_queue_check.py --actionable

# Refresh computed_* fields on each row
.venv/bin/python scripts/acquisition_queue_check.py --apply
```

The checker does **not** search the vault by keywords. It only tests `corpus_slug` (and `requires_pdf` / `media_globs`).

## Adding rows

1. Edit `queue.yaml` (do not auto-generate from wishlist headings).
2. After ingest, set `corpus_slug` and `status: held` or `partial`.
3. Run `acquisition_queue_check.py` if you want a corpus sanity check.
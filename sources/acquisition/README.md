# Acquisition queue

Hand-maintained list of **outstanding** sources (`open`, `partial`, `blocked` only). Remove rows when ingested or dropped; do not archive `closed` rows in this file. **Do not list held corpus here** — see [`../master-source-list.md`](../master-source-list.md) and `sources/corpus/`.

Narrative playbooks stay in [`../wishlist/`](../wishlist/). Add a row when you commit to tracking a named source; link with `legacy_ref`.

**Policy:** [policies/acquisition-queue.md](../../policies/acquisition-queue.md) · **P1 snapshot:** [research/acquisition-frontier.md](../../research/acquisition-frontier.md) (hand-updated)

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

## Upkeep

1. Edit `queue.yaml` directly (do not auto-generate from wishlist headings).
2. After ingest, set `corpus_slug` and `status: partial` or `closed`, or delete the row when the target is fully satisfied.
3. Agents verify `corpus_slug` / PDF / globs by **reading the repo** — see policy **Agent verification**.

## Quick views (ad hoc)

```bash
# Count by status (illustrative)
rg '^    status:' sources/acquisition/queue.yaml | sort | uniq -c

# Open P1 rows
rg -B5 'priority: P1' sources/acquisition/queue.yaml | rg -A2 'id:'
```
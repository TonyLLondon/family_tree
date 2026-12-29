---
slug: acquisition-queue
status: approved
---

# Acquisition queue

Named sources to **obtain**, **finish**, or **close** are tracked in **`sources/acquisition/queue.yaml`**. Wishlist markdown remains the long-form playbook.

## Locations

| Path | Role |
|------|------|
| [`sources/acquisition/index.md`](../sources/acquisition/index.md) | **Start here** — acquisition map (queue vs playbooks vs held vs site registries). |
| [`sources/acquisition/queue.yaml`](../sources/acquisition/queue.yaml) | **Canonical queue** — one hand-edited row per trackable source. |
| [`sources/acquisition/README.md`](../sources/acquisition/README.md) | Field reference and manual upkeep. |
| [`sources/wishlist/`](../sources/wishlist/) | Research memos, URLs, archive notes. |
| [`sources/corpus/<slug>/`](../sources/corpus/README.md) | Held evidence after ingest. |
| [`sources/master-source-list.md`](../sources/master-source-list.md) | Human map of what is in the vault. |
| [`research/bl-catalogue-holds-2026.md`](../research/bl-catalogue-holds-2026.md) | BL **site** view (St Pancras vs Boston Spa). Not a second queue. |
| [`research/tna-kew-holds-2026.md`](../research/tna-kew-holds-2026.md) | Kew FO / BL IOR **piece-level** view. Not a second queue. |

## Status values

| Status | Meaning |
|--------|---------|
| `open` | Not held yet; still pursue. |
| `partial` | Some evidence; **named target** still incomplete. Not “missing full PDF” when evidence pages + transcript are already filed — see [page-capture-sufficient.md](page-capture-sufficient.md). |
| `held` | Rare on the queue — prefer removing the row once ingested; inventory lives in corpus and master-source-list. |
| `blocked` | Tried; no path without new access. Record `blocked_reason`. |
| `closed` | Deliberately not pursuing (superseded, wrong lead). Record `closed_reason`. |

## Workflow

1. Add or update a row in `queue.yaml` when you commit to tracking a source.
2. On ingest: file corpus, set `corpus_slug`, keep `partial` while the named target is incomplete, then **remove the row** when satisfied (inventory lives in corpus + master-source-list). Use `blocked` while a remote agent path still exists; use `closed` only briefly before removing, or record the decision in the wishlist playbook instead.
3. The queue file lists **outstanding** work only — do not keep finished or abandoned rows for history. Keep wishlist prose; use `legacy_ref` to link.
4. In `blocked_reason` / `closed_reason`, separate **agent** attempts from human visit playbooks; see [agent-next-steps.md](agent-next-steps.md).

## Agent verification (no queue checker)

There is **no** automated queue checker. `scripts/acquisition_queue_report.py` only **prints views** (counts, P1, group by `access.repository`). When work touches the queue or an acquisition target, the agent **manually** confirms:

- `corpus_slug` points at `sources/corpus/<slug>/` with `source.yaml` (and opens `reference.md` / extracts when judging completeness).
- **`signals.requires_pdf`** rows only: canonical PDF exists at `files.media_reference` or `original.pdf`. Rows **without** that signal may be satisfied by page PNG(s) + transcription per [page-capture-sufficient.md](page-capture-sufficient.md).
- `signals.media_globs`: paths exist under the repo root.
- Excerpt targets: `reference.md` cites image path(s); transcription covers the cited passage.
- `status` matches intent (`partial` vs `closed` after ingest, `blocked` with a honest `blocked_reason`).

For a session overview, run `scripts/acquisition_queue_report.py` or read `queue.yaml`. Do not add a checker that auto-closes rows or skips reading corpus.

## Relation to source acquisition

[Pursue holdings](source-acquisition.md) per vault policy. The queue tracks outstanding work; it does not replace reading corpus evidence. Whole-work PDF rows imply a **canonical facsimile** plus normal derivative handling — [pdf-corpus-handling.md](pdf-corpus-handling.md).
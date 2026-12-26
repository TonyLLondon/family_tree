---
slug: acquisition-queue
status: approved
---

# Acquisition queue

Named sources to **obtain**, **finish**, or **close** are tracked in **`sources/acquisition/queue.yaml`**. Wishlist markdown remains the long-form playbook.

## Locations

| Path | Role |
|------|------|
| [`sources/acquisition/queue.yaml`](../sources/acquisition/queue.yaml) | **Canonical queue** — one hand-edited row per trackable source. |
| [`sources/acquisition/README.md`](../sources/acquisition/README.md) | Field reference and checker usage. |
| [`sources/wishlist/`](../sources/wishlist/) | Research memos, URLs, archive notes. |
| [`sources/corpus/<slug>/`](../sources/corpus/README.md) | Held evidence after ingest. |
| [`sources/master-source-list.md`](../sources/master-source-list.md) | Human map of what is in the vault. |

## Status values

| Status | Meaning |
|--------|---------|
| `open` | Not held yet; still pursue. |
| `partial` | Some evidence; target incomplete (set explicitly, or `signals.requires_pdf`). |
| `held` | Rare on the queue — prefer removing the row once ingested; inventory lives in corpus and master-source-list. |
| `blocked` | Tried; no path without new access. Record `blocked_reason`. |
| `closed` | Deliberately not pursuing (superseded, wrong lead). Record `closed_reason`. |

## Workflow

1. Add or update a row in `queue.yaml` when you commit to tracking a source.
2. Optionally run **`scripts/acquisition_queue_check.py`** — it only verifies `corpus_slug` / PDF / `media_globs`, not keyword guesses.
3. On ingest: file corpus, set `corpus_slug`, set `held` or `partial`.
4. Keep wishlist prose; use `legacy_ref` to link. Do not delete wishlist files until the row is `held`, `blocked`, or `closed` and notes are folded into corpus or master-source-list.
5. In `blocked_reason` / `closed_reason`, separate **agent** attempts from human visit playbooks; see [agent-next-steps.md](agent-next-steps.md).

## Relation to source acquisition

[Pursue holdings](source-acquisition.md) per vault policy. The queue tracks outstanding work; it does not replace reading corpus evidence.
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
| [`sources/acquisition/README.md`](../sources/acquisition/README.md) | Field reference and manual upkeep. |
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
2. On ingest: file corpus, set `corpus_slug`, keep `partial` while the named target is incomplete, then **remove the row** when satisfied (inventory lives in corpus + master-source-list). Use `blocked` while a remote agent path still exists; use `closed` only briefly before removing, or record the decision in the wishlist playbook instead.
3. The queue file lists **outstanding** work only — do not keep finished or abandoned rows for history. Keep wishlist prose; use `legacy_ref` to link.
4. In `blocked_reason` / `closed_reason`, separate **agent** attempts from human visit playbooks; see [agent-next-steps.md](agent-next-steps.md).

## Agent verification (no queue script)

There is **no** automated queue checker. When work touches the queue or an acquisition target, the agent **manually** confirms:

- `corpus_slug` points at `sources/corpus/<slug>/` with `source.yaml` (and opens `reference.md` / extracts when judging completeness).
- `signals.requires_pdf` rows: canonical PDF exists at `files.media_reference` or `original.pdf`.
- `signals.media_globs`: paths exist under the repo root.
- `status` matches intent (`partial` vs `closed` after ingest, `blocked` with a honest `blocked_reason`).

For a session overview, read `queue.yaml` and filter by `status` / `priority` in the editor or with ad-hoc `rg` — do not add a replacement batch script without approval.

## Relation to source acquisition

[Pursue holdings](source-acquisition.md) per vault policy. The queue tracks outstanding work; it does not replace reading corpus evidence.
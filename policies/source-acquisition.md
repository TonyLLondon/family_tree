---
slug: source-acquisition
status: approved
---

# Source acquisition

This vault is a **private research project**. The operational goal is to **hold** evidence—PDFs, scans, machine extracts, and agent or human transcriptions—not to leave named sources uncollected because they are modern, commercial, or behind a paywall.

## Agent behavior

- Pursue every named source through practical channels: Internet Archive, library and archive catalogs, retail ebooks, reproduction orders, open web captures, and files the user places in `manual/` (relocate into `media/` or `sources/corpus/<slug>/` per ingest workflow).
- Use **browser-fleet** for gated web PDFs and bot checks ([browser-fleet-vault.md](browser-fleet-vault.md)); use MCPBundles **internet-archive** for Wayback and IA catalog/OCR. Do not use T3 `preview_*` for this repo.
- When a **live** site times out or resets, agents use **Wayback** (CDX + `web/…id_/` fetch) or IA catalog search on the same turn — not “retry when the site is back” and not user-delegated lookups ([agent-next-steps.md](agent-next-steps.md)).
- Use authenticated browser or API access when the user’s subscriptions or institutional logins apply.
- **Do not** treat “copyrighted” or “paywalled” as a reason to skip acquisition, decline a user request to “get everything outstanding,” or leave wishlist rows in a permanent “do not obtain” state. If a copy cannot be found after a real search, record what was tried in `reference.md` or the wishlist—not a blanket refusal on rights grounds.
- **Do not** ask the user to run catalog lookups or paste back identifiers the agent can pursue with tools; see [agent-next-steps.md](agent-next-steps.md) (**No user lookups**).
- After bytes are in the repo, file `source.yaml`, `reference.md`, and source cards as usual. Reader-facing `people/` / `topics/` / `stories/` prose still follows editorial rules (e.g. no raw platform URLs); that is separate from **vault** acquisition.
- Track outstanding and partial holdings in [`sources/acquisition/queue.yaml`](../sources/acquisition/queue.yaml) (start at [acquisition/index.md](../sources/acquisition/index.md); hand-edited; agents verify `corpus_slug` and status manually — [acquisition-queue](acquisition-queue.md)).
- When only **specific pages** matter, holding facsimile PNG(s) plus corpus transcription satisfies acquisition — [page-capture-sufficient.md](page-capture-sufficient.md). Do not keep queue rows open solely to obtain a full-work PDF.
- After PDF bytes are filed: keep the **canonical** scan, add searchable/OCR derivatives per [pdf-corpus-handling.md](pdf-corpus-handling.md); never delete the facsimile PDF because OCR exists.

## Distinction

| Layer | Acquisition |
|-------|-------------|
| **Vault** (`sources/corpus/`, `media/`, `research/`, `sources/acquisition/`, wishlist) | Maximize holdings for genealogy work. |
| **Published site** (`web/`) | Serves what the build copies; does not limit what the private vault may store. |
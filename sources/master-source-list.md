# Master source list (inventory)

One map of **where evidence lives** in this vault. **Outstanding work:** [acquisition/index.md](acquisition/index.md) → [acquisition/queue.yaml](acquisition/queue.yaml). Per-topic playbooks: [wishlist/](wishlist/).

## Ingested corpus

Bundles under `sources/corpus/<slug>/` — provenance (`source.yaml`), extracts (`extracted.pdf.md` / `extracted.web.md`), optional mirrors. **Authoritative slug table:** [corpus/README.md](corpus/README.md). **Alphabetical / themed index (one link per slug):** [corpus-bibliography.md](corpus-bibliography.md) — regenerate with `scripts/generate_corpus_bibliography.py`.

## Citation cards

Thin topical cards in **`sources/*.md`** (work- or site-oriented filenames). Line hubs (`topics/*.md`) and [topics/index.md](../topics/index.md) also aggregate links.

**Cluster hubs** (many `corpus/<slug>/` on one page): [nypl-burgess-corpus-cluster.md](nypl-burgess-corpus-cluster.md), [lewis-white-roche-ireland-corpus-cluster.md](lewis-white-roche-ireland-corpus-cluster.md), [missions-bahai-babi-corpus-cluster.md](missions-bahai-babi-corpus-cluster.md), [persia-modern-scholarship-corpus-cluster.md](persia-modern-scholarship-corpus-cluster.md), [baltic-erbe-stump-corpus-cluster.md](baltic-erbe-stump-corpus-cluster.md), [wright-burials-persia-corpus.md](wright-burials-persia-corpus.md).

- [rufus-anderson-1872-history-missions-oriental-churches.md](rufus-anderson-1872-history-missions-oriental-churches.md) — American Board *History of the missions* (1872); Daoud Khan / Nestorian Urmia extracts in [corpus/…/reference.md](corpus/rufus-anderson-1872-history-missions-oriental-churches/reference.md).
- [ter-hovhaneants-1880-patmutiwn-nor-jughayu.md](ter-hovhaneants-1880-patmutiwn-nor-jughayu.md) — Armenian original for Mayor Khan / Isfahan army.
- [qdl-ior-l-ps-5-451-daood-khan-1847.md](qdl-ior-l-ps-5-451-daood-khan-1847.md) — 1847 Nestorian superintendence.
- [minasyan-2003-role-armenians-persian-army.md](minasyan-2003-role-armenians-persian-army.md) — 1811 Saginov flight.
- [lessona-i-babi-1881.md](lessona-i-babi-1881.md) — Daud kan in Tabriz, 1862.
- [tsertsvadze-baratashvili-saginashvili.md](tsertsvadze-baratashvili-saginashvili.md) — aznauri Saginashvili house; parentage still open.
- [saginian-register-web-captures.md](saginian-register-web-captures.md) — remaining collaborative pages from the 26 December 2026 register close-out.

## Vaud parish and civil registers

Single-entry bundles named `<year>-<event>-<person>` under `sources/corpus/`, taken from the Archives cantonales vaudoises through DAVEL (`scripts/davel.py`). Each holds the entry image, French transcription and English translation; full page scans are in [media/docs/vaud-parish/](../media/docs/vaud-parish/).

## Manual / working extracts

Working translations alongside corpus bundles: e.g. Beytoote article — [annotated English](../sources/corpus/beytoote-stump-dentist-atabak-ahmadshah/translation.en.md) (lives under `corpus/…/` with the web capture).

## Structured tree and people

| Asset | Role |
|-------|------|
| [Structured family tree](../family-tree.json) | Canonical structured tree (web app); schema 2 — sync from vault via [../scripts/sync_family_tree_json.py](../scripts/sync_family_tree_json.py) |
| [people/](../people/) | Person pages → sources, corpus, media |

## Media and archive

| Asset | Role |
|-------|------|
| [media/](../media/) | Scans, albums, PDFs — layout in [index.md](../index.md) |
| [archive/](../archive/) | legacy export, exports, non-canonical bundles — [archive/index.md](../archive/index.md) |

## Wishlist (sources to obtain)

Planned purchases, free URLs to mine, archive leads: **[wishlist/README.md](wishlist/README.md)**.

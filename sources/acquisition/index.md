# Acquisition map

**Start here.** Outstanding work lives in one file: [`queue.yaml`](queue.yaml).

| Question | Go to |
|----------|--------|
| What is still outstanding? | [`queue.yaml`](queue.yaml) — `open` · `partial` · `blocked` |
| How do I get a named source? | [Wishlist](../wishlist/README.md) playbooks (`legacy_ref` on the queue row) |
| What is already held? | [`../master-source-list.md`](../master-source-list.md) · [`../corpus/`](../corpus/README.md) |
| Where is a physical hold? | Queue `access.repository` / `access.site` · [BL sites](../../research/bl-catalogue-holds-2026.md) · [Kew FO / IOR](../../research/tna-kew-holds-2026.md) · [no-BL remote scout](../../research/no-bl-remote-scout-2026.md) |
| Field names and upkeep | [`README.md`](README.md) · [policy](../../policies/acquisition-queue.md) |

**Playbooks = how. Queue = whether. Corpus = done.**

Site registries are **views**, not second queues. [`research/acquisition-frontier.md`](../../research/acquisition-frontier.md) is retired — use the report script for P1. Do not copy FO piece numbers or BL shelfmarks into extra memos; put IDs on the queue `access` map and keep the piece tables in the two registries.

## Live views

```bash
.venv/bin/python scripts/acquisition_queue_report.py
.venv/bin/python scripts/acquisition_queue_report.py --priority P1
.venv/bin/python scripts/acquisition_queue_report.py --repository tna
.venv/bin/python scripts/acquisition_queue_report.py --repository bl
.venv/bin/python scripts/acquisition_queue_report.py --repository familysearch
.venv/bin/python scripts/acquisition_queue_report.py --repository familysearch-online
.venv/bin/python scripts/acquisition_queue_report.py --repository dazd
```

The report prints counts, P1 rows, and groups by `access.repository`. It does **not** check corpus completeness — agents still verify `corpus_slug` by reading the bundle ([policy](../../policies/acquisition-queue.md)).

## Physical sites (short)

| Site | What belongs there |
|------|--------------------|
| **St Pancras** | BL published books, journals, reading-room databases |
| **Boston Spa** | BL deep store / UKRR — e.g. Elgood 1951 **W91/4424**; ~48 h to London |
| **Kew** | TNA: FO, PROB, HO, CO, WO, … |
| **BL searcharchives** | India Office Records (IOR) — same city as St Pancras, different catalogue |
| **FamilySearch Centre** | Centre-only film images (Griffiths, Montagnon, Chile Mora, **Maule parish Pérez/Escobar**, probate) — [familysearch-centre.md](../wishlist/familysearch-centre.md) |
| **FamilySearch online** | Films and indexes open from a home session, listed under repository `familysearch-online`: Chanco parish registers, Zara registers, Blaenavon and Dowlais |
| **Zadar** | DAZD portal / parchments; ZKZd Ms. 910 |
| **Bern** | Swiss Federal Archives (BAR) — Tehran representation dossiers, e.g. Stump *Immatriculation* files |

Detail: [british-library.md](../wishlist/british-library.md) · [bl-catalogue-holds-2026.md](../../research/bl-catalogue-holds-2026.md) · [tna-kew-holds-2026.md](../../research/tna-kew-holds-2026.md).

---
slug: page-capture-sufficient
status: approved
---

# Page capture sufficient for acquisition

Genealogy and citation work often needs **specific pages**, not an entire published work. When the queue names a source, satisfaction is judged against **what evidence the tree or narrative requires**, not against holding a full PDF or ebook by default.

## What satisfies a row

When the research target is a passage, footnote, register folio, or other **bounded excerpt**:

| Held | Role |
|------|------|
| **Page image(s)** | PNG, JPG, or TIFF of the relevant spread(s) in `media/` or `sources/corpus/<slug>/images/` (or linked from `source.yaml` / `reference.md`) |
| **Corpus bundle** | `sources/corpus/<slug>/` with `source.yaml`, `reference.md`, and a human **`transcription*.md`** or **`translation*.md`** (or defensible extract) for the cited text |

That combination is **enough to remove the queue row** and treat acquisition as complete for that target. A canonical full-work PDF is **optional** unless the row explicitly requires the whole file (see below).

## Queue signals

- Set **`signals.requires_pdf: true`** only when the named target is the **entire** work (full monograph for blanket search, complete film, archival volume with unknown folio).
- For excerpt targets, phrase the row title around the **pages or passage** (e.g. “pp. 366–367”, “footnote 125”) and **do not** set `requires_pdf`.
- **`status: partial`** means something is still missing for the **named** target—not “we lack a redundant full PDF when evidence pages are already filed.”

## Relation to other policies

- [evidence-over-files.md](evidence-over-files.md): the facsimile of the record page plus transcription is primary evidence for vault work.
- [acquisition-queue.md](acquisition-queue.md): remove satisfied rows; inventory lives in corpus and master-source-list.
- [source-acquisition.md](source-acquisition.md): still pursue whole works when the wishlist or a row genuinely needs them; do not chase a full IA borrow when the cited pages are already held.
- [foreign-primary-excerpts.md](foreign-primary-excerpts.md): when the **full** foreign-language work is held, genealogical passages still need PNG + transcription + translation in the bundle.

## Examples (vault)

| Need | Sufficient holding |
|------|---------------------|
| Stump as “Dr. Schtomp” in Ghanoonparvar *Savushun* | [savushun-daneshvar-schtomp-false-teeth-ghanoonparvar-pp366-367](../sources/corpus/savushun-daneshvar-schtomp-false-teeth-ghanoonparvar-pp366-367/) + PNG in `media/docs/` — not the full IA novel PDF |
| Saginian / Daoud Khan footnote in *Proche-Orient chrétien* 1972 t. 22 | [proche-orient-chretien-1972-daoud-khan-saginian-seguinoff](../sources/corpus/proche-orient-chretien-1972-daoud-khan-saginian-seguinoff/) + page PNG — not full volume PDF |

Optional full-work copies may remain on a **wishlist playbook** for literary or broad search interest; they do not need a queue row once excerpt evidence is filed.
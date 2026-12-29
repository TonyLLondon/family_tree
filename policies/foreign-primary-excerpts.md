---
slug: foreign-primary-excerpts
status: approved
---

# Foreign-primary excerpt bundles

How to file **genealogically relevant passages** from a **whole work** held in the vault (usually a foreign-language book or serial) when reader-facing prose must cite **facsimile + original wording + English sense**.

Complements [page-capture-sufficient.md](page-capture-sufficient.md) (excerpt targets may omit full PDF), [pdf-corpus-handling.md](pdf-corpus-handling.md) (canonical scan, OCR, `extracted.pdf.md`), and [evidence-over-files.md](evidence-over-files.md).

## When this policy applies

| Situation | Workflow |
|-----------|----------|
| Queue row names **only specific pages** | [page-capture-sufficient.md](page-capture-sufficient.md) — PNG + transcript may be enough; full PDF optional. |
| **Full work** acquired (PDF in `media/` or corpus) and tree/narrative cites **bounded passages** | This policy — add excerpt bundle **inside** `sources/corpus/<slug>/` without replacing the canonical PDF. |
| Plain-text edition elsewhere (lib.ru, etc.) | May ingest as a **second slug** for grep; **quotes in people/topics/stories** still anchor to **scan PNG + transcription** when the vault holds the facsimile. |

## Required artifacts per excerpt

For each passage the vault will cite (one logical beat — a printed spread, a register act, a footnote block):

| Artifact | Rule |
|----------|------|
| **Page image** | PNG (or JPG) under `sources/corpus/<slug>/images/` or linked `media/docs/`; **render from canonical PDF** at readable DPI (typically 2–2.5×); filename includes **printed page** or stable label (e.g. `printed-p122-tabriz-english-merchants-1834.png`). |
| **Source-language transcription** | `transcription-<topic>.<lang>.md` — YAML frontmatter: `source_file`, `language`, `printed_page`, `pdf_page` (if different), optional `person:` / `chapter:`. Body opens with **embedded image** (`![…](images/…)`), then **full excerpt text** in the original language from **facsimile/vision**, not raw OCR dump. Mark illegible bits `[…]`. |
| **English translation** | `translation-<topic>.en.md` — same frontmatter fields; **same image** at top; faithful translation for non-specialist readers; keep **names, numbers, dates** explicit; short **Reading** section for genealogy (tree links, what is *not* claimed). **English-primary sources:** one `transcription-<topic>.en.md` with image + cleaned text is enough; omit a duplicate translation file. |
| **Index** | `reference.md` lists every excerpt triple (image + transcription + translation) in a **Transcripts** section; search index may stay separate. |

Register all transcript paths in `source.yaml` `files:` (list or keyed names).

## Whole-work derivatives (same bundle)

Before or in parallel with excerpts:

1. Canonical PDF at `files.media_reference` — **never delete** ([pdf-corpus-handling.md](pdf-corpus-handling.md)).
2. `ingest_source.py pdf` → `extracted.pdf.md`; if image-only, **OCRmyPDF** searchable sibling and refresh markdown for `rg`.
3. `reference.md` — what the work is, languages, pagination note (PDF vs printed), grep tips.

Excerpt filing is **not** complete until the passages the playbook names have the triple above.

## Integration

- **`people/*.md` / `topics/*.md` / `stories/*.md`:** cite **corpus transcription or translation** (or `reference.md` anchor), not platform URLs; keep machine IDs in Evidence / YAML.
- **`sources/*.md` cards** and **wishlist playbooks:** point at `reference.md`; mark passage work **done** when excerpt triples exist.
- **Working vault** (`research/`, warehouse maps): may summarise; link to corpus excerpts for quotations.

## Agent checklist (foreign-primary whole work)

1. Hold canonical PDF + ingest + searchable layer if needed ([pdf-corpus-handling.md](pdf-corpus-handling.md)).
2. Search / playbook → list **excerpt targets** (printed pages + why).
3. For each target: export PNG → `transcription.*.<lang>.md` → `translation.*.en.md` → wire `reference.md` + `source.yaml`.
4. Update person/topic evidence bullets with links to **translation** (or transcription for readers who read the language).
5. Do **not** run marker/Hugging Face unless layout-quality markdown for the **whole** book is explicitly needed.

## Examples (vault)

| Work | Pattern |
|------|---------|
| **Korf** *Vospominaniia o Persii* (Russian) | [korf-vospominanie-o-persii-1834-1835-rgo](../sources/corpus/korf-vospominanie-o-persii-1834-1835-rgo/reference.md) — `transcription.*.ru.md` + `translation.*.en.md` + PNGs |
| **Wolff** *Mission to Bokhara* (English) | [narrative-mission-bokhara](../sources/corpus/narrative-mission-bokhara/reference.md) — `transcription-burgess-tabriz-hostage.en.md` only |
| **Wright** burials article (English) | [wright-burials-british-in-persia](../sources/corpus/wright-burials-british-in-persia/reference.md) — two excerpt transcriptions + journal facsimiles |
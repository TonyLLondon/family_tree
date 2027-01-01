---
slug: pdf-corpus-handling
status: approved
---

# PDF corpus handling

Rules for **holding**, **deriving**, and **searching** PDFs in the private vault. Complements [page-capture-sufficient.md](page-capture-sufficient.md) (excerpt targets) and [source-acquisition.md](source-acquisition.md) (pursue holdings).

## Never delete the canonical scan

When a PDF is the acquired evidence (remote download, safe-view assembly, user drop in `manual/`, etc.):

- **Keep** the file at `files.media_reference` (usually `media/docs/…`) or `sources/corpus/<slug>/original.pdf`.
- OCR, re-extract, searchable copies, and split excerpts are **derivatives**. They do **not** replace or remove the canonical bytes.
- Relocate into `media/` or corpus per ingest workflow; do not delete because a derivative exists.

## File roles

| Artifact | Typical path | Role |
|----------|--------------|------|
| **Canonical PDF** | `media/docs/<slug>.pdf` or `corpus/.../original.pdf` | Facsimile the vault cites; SHA in `source.yaml` `fetches[]`. |
| **Searchable PDF** (optional) | Same stem + `-searchable.pdf` next to canonical | Same page images + hidden OCR text layer for Preview/Acrobat search. **Not** a second canonical unless `source.yaml` says so. |
| **`extracted.pdf.md`** | `sources/corpus/<slug>/` | Machine extract for `rg` and agents. Regenerate; may be `.bak` after re-extract. |
| **`transcription*.md` / `translation*.md`** | Same bundle | Human (or agent vision) cleanup for citations — **evidence prose**, not a dump of broken OCR. |
| **Page PNGs** | `corpus/.../images/` or `media/docs/` | Per [page-capture-sufficient.md](page-capture-sufficient.md). |

Register derivatives in `source.yaml` `files:` (e.g. `searchable_pdf`, `pdf_markdown`) and summarize in `reference.md`.

## Image-only vs text-layer PDFs

**Detect:** If `ingest_source.py pdf` yields nonsense picture OCR or empty text, treat the PDF as **image-only** (scans, safe-view assemblies, old Cyrillic/Latin prints).

| Stage | Tool | When |
|-------|------|------|
| First ingest | `scripts/ingest_source.py pdf` (pymupdf4llm) | Always — provenance, thin extract, page markers. |
| **Search (image-only scans)** | **OCRmyPDF** + Tesseract langs (`rus`, `eng`, …) → `-searchable.pdf` | **Default** for whole-work search in Preview/Acrobat and for `fitz`/`pdftotext` grep. **No Hugging Face.** Vault keeps canonical + searchable sibling. |
| Searchable markdown | `scripts/marker_reextract.py --slug … --force-ocr [--backup]` | **Optional** — only when you need **repo markdown** with layout/columns better than text pulled from `-searchable.pdf`, or OCRmyPDF quality is poor. **Do not** run marker in parallel “because OCRmyPDF ran.” |
| Markdown from searchable PDF | Extract text from `-searchable.pdf` → replace `extracted.pdf.md` (or `extracted-searchable.pdf.md`) | Cheap corpus `rg` without marker — see Korf bundle. |
| Targeted pages only | PNG + `transcription*.md` | Genealogy need is a few folios — [page-capture-sufficient.md](page-capture-sufficient.md). |

Do **not** treat pymupdf4llm garbage OCR as finished work. For image-only PDFs, **OCRmyPDF first**; add marker only if markdown quality still matters.

## Language and OCR

- Set Tesseract / OCRmyPDF languages to match the **source** (e.g. Korf memoir → `rus+eng`).
- Plain-text editions elsewhere (e.g. lib.ru) may be ingested as a **separate** corpus slug for grep; they do not replace the scan PDF.
- Gated viewers (RGO safe-view, IA borrow pages): page JPEG harvest is valid acquisition; document method in `reference.md`.

## `source.yaml` minimum for PDF bundles

- `files.media_reference` or `original.pdf`
- `files.pdf_markdown`: `extracted.pdf.md`
- Optional: `files.searchable_pdf`, `files.transcription_*`
- `remote.webpage_url` when catalog landing differs from bytes
- `fetches[]` with `sha256` of the **canonical** PDF

## Example (vault)

**Korf — *Vospominaniia o Persii* (RGO, 1838 scan assembly):**

| File | Path |
|------|------|
| Canonical facsimile | `media/docs/korf-vospominanie-o-persii-1838-rgo.pdf` |
| Searchable derivative | `media/docs/korf-vospominanie-o-persii-1838-rgo-searchable.pdf` |
| Bundle | `sources/corpus/korf-vospominanie-o-persii-1834-1835-rgo/` |

Acquisition script (one-off): `media/originals/korf-1838/korf-rgo-download-pages.py` — not policy, not rerun automatically.

Excerpt filing (Tabriz trade, **Борджесъ**): [foreign-primary-excerpts.md](foreign-primary-excerpts.md).

## Agent checklist after new PDF bytes land

1. `ingest_source.py pdf` with `--media-reference` when scan lives under `media/`.
2. Open `extracted.pdf.md` — if unusable, plan marker and/or OCRmyPDF (do not delete canonical PDF).
3. Write `reference.md` (what it is, language, derivatives, search tips).
4. Add thin `sources/<card>.md` if the work is cite-worthy on its own.
5. For whole-work search targets, add row to `reextract-manifest.yaml` or run marker once; register outcome in `reference.md`.
6. When the tree cites **passages** from a foreign-language whole work, file excerpt triples (PNG + source-language transcription + English translation) per [foreign-primary-excerpts.md](foreign-primary-excerpts.md).
# Denis Wright (1977) — acquisition scout

**Work:** Denis Wright, *The English amongst the Persians during the Qajar period 1787–1921* (London: Heinemann, 1977). **xv, 218 pp.**

**As of:** 2026-12-26

## Identifiers

| Type | Value |
|------|-------|
| **ISBN** | 0434878200 / 9780434878208 |
| **LCCN** | 77371483 |
| **OCLC** | 2971310 |
| **Open Library** | [catalogue record](https://openlibrary.org/works/OL5174980W) |
| **OBNB** | [Open British National Bibliography record](https://obnb.uk/p7372852-the-english-amongst-the-persians-during-the-qajar-period-1787-1921) — bibliography pp. 201–210, index |

## British Library — **primary path** (shelf + reading room)

**Verdict:** **Held in print, all copies reported available.** No BL-hosted full-text PDF or e-book (`electronicServices: null`; catalogue availability `available_in_library` only). **Online** = catalogue + Google Books **cover thumbnail** only — not page delivery.

| Field | Value |
|-------|-------|
| **Record** | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&search_scope=MyInst_and_CI&lang=en&docid=alma990073728520109251) |
| **ISBN** | 0434878200 |
| **Imprint** | London : Heinemann, **1977** · Wright, Denis, 1911-2005 |
| **Primo delivery (2026-12-26, guest JWT, `skipDelivery=N`)** | Three **physical** holdings, each `availabilityStatus: available` |

| Shelfmark | Storage | Delivery hint (catalogue text) |
|-----------|---------|--------------------------------|
| **X.800/26004** | **St Pancras** | London **~70 min** |
| **V 20308** | **St Pancras** | London **~70 min** |
| **77/15879** | **Boston Spa** | London **~48 h** if you order that copy ahead |

**Practical visit:** Order either **St Pancras** copy for a normal research day; **Boston Spa** copy only if you pre-request (~48 h). Vault already holds Ch. 7 — full book still needs **reading-room capture** or **used purchase** (then agent ingest to `media/`). Playbook: [british-library.md](../sources/wishlist/british-library.md) (§ Wright 1977).

**Request in catalogue:** Signed-in **Reader** pass (`scripts/bl_session_env.sh --login --check`); guest JWT returns holdings but not item basket.

```bash
.venv/bin/python scripts/bl_search.py resolve "Denis Wright English amongst the Persians 1977"
# Holdings detail: Primo search with skipDelivery=N (see research/bl-catalogue-holds-2026.md)
```

Site table: [bl-catalogue-holds-2026.md](bl-catalogue-holds-2026.md) · playbook [sources/wishlist/british-library.md](../sources/wishlist/british-library.md).

## Internet Archive — blocked

| Field | Value |
|-------|-------|
| **URL** | https://archive.org/details/englishamongstpe0000wrig |
| **Collections** | `internetarchivebooks`, **`printdisabled`** |
| **User check** | **Borrow N/A**; **limited preview** only |
| **Anonymous download** | PDF / DjVuTXT → **403** |

See also [wright-1977-internet-archive-2026.md](wright-1977-internet-archive-2026.md) (IA-focused note).

## HathiTrust — not pursued (no partner login)

Michigan scan exists ([HathiTrust record](https://catalog.hathitrust.org/Record/000214324)) but rights are **search-only** without a partner account; **BL shelf** is the documented path.

## Google Books — preview (not BL)

https://books.google.com/books?id=7eVtAAAAMAAJ — digitized from **University of Michigan**; TOC visible (e.g. **“The World of Business”**); not a full free PDF.

## Bahai Library — **not** full text

| URL | Verdict |
|-----|---------|
| https://bahai-library.com/pdf/w/wright_english_persians_qajar.pdf | **6 pages** only (~235 KiB) — title/copyright + front matter sample; **does not close** `requires_pdf` queue row |
| HTML | https://bahai-library.com/wright_english_persians_qajar — grep / orientation |

Agent probe saved to gitignored `media/originals/persian-press/wright-english-amongst-persians-bahai-library.pdf` (do not treat as canonical).

## Already in vault

| Holding | Path |
|---------|------|
| **Ch. 7 Burgess** (~7 pp user scan) | [denis-wright-english-amongst-persians-burgess](../sources/corpus/denis-wright-english-amongst-persians-burgess/reference.md) |
| **1998 *Iran* burials** | [wright-burials-british-in-persia](../sources/corpus/wright-burials-british-in-persia/reference.md) |

## Queue

`wright-1977-burials-british-persia-complete` — **partial** until **full** 218-page PDF in `media/`.

## Acquisition paths (playbook — not agent closing steps)

| Path | Detail |
|------|--------|
| **BL St Pancras** | Request **X.800/26004** or **V 20308**; target pp. **96–98**, **1848 succession**, index — see [british-library.md](../sources/wishlist/british-library.md). |
| **Used copy** | ISBN **0434878200** — agent follow-on when bytes exist: ingest → `media/` + corpus. |
| **Agent** | Re-check `manual/` for unfiled Wright PDFs; expand corpus excerpts; update queue when full PDF is held. |
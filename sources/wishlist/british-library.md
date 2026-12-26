# British Library — reading-room playbook

**Acquisition queue:** [../acquisition/queue.yaml](../acquisition/queue.yaml) — filter `legacy_ref: sources/wishlist/british-library.md`.

On-site research at **St Pancras (London)** for material that is not worth buying, not on free IA, or needs **India Office / Persian imprint** consultation. Legacy scratch list: [british-library-notes.md](../british-library-notes.md).

---

## Before you go

| Step | Detail |
|------|--------|
| **Reader Pass** | Register or renew at [British Library — Using the Library](https://www.bl.uk/visit). Pass rules changed **March 2024** — renew if last visit was before that. |
| **Catalogues** | **Published books & journals:** [Explore the British Library](https://explore.bl.uk/) (Primo). **MSS / IOR / EAP:** [Archives and Manuscripts](https://searcharchives.bl.uk/). |
| **Order ahead** | Use Explore “Request” / reading-room basket; allow lead time for stacks fetch (especially IOR). |
| **What to bring** | Laptop, USB if copying permitted, pencil-only rules for special collections — check item-level restrictions. |

---

## Vault workflow after a visit

1. Note **shelfmark**, **title**, **pages consulted** in the wishlist row or corpus `reference.md`.
2. **Photograph or scan** allowed pages → `manual/`, then **`media/`** or **`sources/corpus/<slug>/images/`** (do not delete originals).
3. Transcribe or summarise in corpus **`reference.md`**; ingest PDFs with `scripts/ingest_source.py` when you have a full file.
4. Update **`sources/acquisition/queue.yaml`** — close or drop the row when the target passage is captured.

---

## Lines that routinely need the BL

| Topic | What to look for | Vault pointer |
|-------|------------------|---------------|
| **Persia / Tabriz / missions** | Anderson, Perkins, consular narratives; Persian press histories | [burgess-tna-persia.md](burgess-tna-persia.md) (IOR cross-refs); [kavkaz-berzhe.md](kavkaz-berzhe.md) |
| **India Office** | Cormick, Burgess context (often **also** TNA) | IOR/L/PS/* in [burgess-tna-persia.md](burgess-tna-persia.md) |
| ***Kavkaz* newspaper** | Tiflis 1846–1918 — likely **East View** at UK universities; BL reading rooms spotted original | [kavkaz-berzhe.md](kavkaz-berzhe.md) |
| **Armenian / Julfa** | EAP digitised rare books (online); **Persian 2000 *Tarikh-e Jolfa*** as **published** book | [saginian.md](saginian.md); Shermazanean EAP already in [corpus](../corpus/shermazanean-1890-nivter/) |
| **Saginian / Nestorian** | ***Proche-Orient chrétien*** **t. 22 (1972)** — footnote (125) / Sarparast | [proche corpus](../corpus/proche-orient-chretien-1972-daoud-khan-saginian-seguinoff/reference.md); § below |
| **Elgood / medical Persia** | CUP 1951 — legal deposit or inter-library | [stump.md](stump.md) |
| **KBT / charities** | Keep Britain Tidy annual reports (legal deposit) | [david-john-lewis-kbt.md](david-john-lewis-kbt.md) |

---

## Persian 2000 *Tāriḵ-e Jolfā-ye Eṣfahān* (Der Hovhāniān)

**Policy:** No paid Iranian retail / Ketabnak for this title. **Substitute in vault:** Ter Hovhaneants vol. 1–2 (Armenian) + secondary citations to **Persian p. 307** (Mayor Khan).

If a full Persian text is still wanted for pagination alignment (Alam/Eghbal footnotes):

| Search | Action |
|--------|--------|
| **Explore** | `Tarikh Julfa Isfahan` · `Der Hovhaneants` · `تاریخ جلفای اصفهان` · publishers **Nashr-i Zindahrud** / **Naqsh-i Khurshid** · year **2000–2001** · Open Library [OL13107383M](https://openlibrary.org/books/OL13107383M/Tarikh-i_Julfa-yi_Isfahan) |
| **On shelf** | If held: read **p. 307** (Mayor Khan) and any **Saginian / Daoud Khan** index hits; camera-copy allowed pages into `sources/corpus/tarikh-e-jolfa-esfahan-2000-persian/` |
| **Not held** | Ask **Reference team** (Explore help); try **WorldCat** → another UK library via **inter-library loan** (British Library ILL service if eligible) |

Queue row: `tarikh-e-jolfa-2000-persian` — **blocked** for paywalled retail; BL is the documented path.

---

## BL acquisition list — *Proche-Orient chrétien* t. 22 (1972)

| Field | Detail |
|-------|--------|
| **Title** | *Proche-Orient chrétien* — revue trimestrielle d'études et d'informations (ecumenical quarterly; French) |
| **Volume** | **Tome 22** = **1972** (vol. 1 began 1951) |
| **ISSN** | **0032-9622** |
| **Publisher** | Séminaire Sainte-Anne, Jérusalem (later Beirut/Jerusalem imprints — confirm on spine) |
| **Catalogue** | [ISSN 0032-9622 record](https://catalogue.bl.uk/nde/fulldisplay?vid=44BL_MAIN:BLL01_NDE&docid=alma990078784040109251&lang=en) (browser-fleet **2026-12-26**). **Shelfmark:** **6850.605500** (Boston Spa). Header claims **v. 20 (1970)–v. 42 (1992)** but **Stock Incomplete** — on-shelf parts are **1987–1992 only**; **t. 22 (1972) not listed**. Memo: [research/bl-proche-orient-catalog-2026.md](../../research/bl-proche-orient-catalog-2026.md). |
| **BL visit** | Do **not** order **6850.605500** expecting 1972; pursue Dialnet / publisher / NYPL \*ZAN-1540 for full t. 22 (see memo). |
| **IA (not viable)** | https://archive.org/details/proche-orient-chretien_1972_22 — item restricted; **Borrow not available** (2026-12-26); anonymous download **401** |
| **Vault need** | Full **t. 22** PDF or bound volume. **Minimum capture:** pp. **~400–410** (viewer [p. 404](https://archive.org/details/proche-orient-chretien_1972_22/page/404/mode/1up)) — footnote **(125)** (Daoud Khan **Saginian / Séguinoff**) and adjacent **Sarparast** prose. Excerpt PNGs + transcripts already in [corpus](../corpus/proche-orient-chretien-1972-daoud-khan-saginian-seguinoff/). |
| **After visit** | Scan allowed pages → `manual/` → `media/docs/` or `sources/corpus/proche-orient-chretien-1972-daoud-khan-saginian-seguinoff/`; run `ingest_source.py` if full PDF; close or keep **partial** queue row `proche-orient-chretien-1972-vol22-full` when satisfied |

People / narrative: [Daoud Khan Saginian](../../people/daoud-khan-saginian.md) · [saginian.md](saginian.md).

---

## Reference desk

- [Ask the Reference team](https://www.bl.uk/help/reference-services) if Explore and searcharchives both fail — provide transliterated and vernacular titles.
# British Library — reading-room playbook

**Acquisition map:** [../acquisition/index.md](../acquisition/index.md) · queue: [../acquisition/queue.yaml](../acquisition/queue.yaml) — filter `legacy_ref: sources/wishlist/british-library.md`.

On-site research at **St Pancras (London)** for material that is not worth buying, not on free IA, or needs **India Office / Persian imprint** consultation. Legacy scratch list: [british-library-notes.md](../british-library-notes.md).

---

## Before you go

| Step | Detail |
|------|--------|
| **Reader Pass** | Register or renew at [British Library — Using the Library](https://www.bl.uk/visit). Pass rules changed **March 2024** — renew if last visit was before that. |
| **Catalogues** | **Published books & journals:** [catalogue.bl.uk](https://catalogue.bl.uk/) (Primo NDE; CLI: `scripts/bl_search.py`). Legacy Explore URL redirects here. **MSS / IOR / EAP:** [Archives and Manuscripts](https://searcharchives.bl.uk/). |
| **CLI session** | Repo `.env` (`BL_USERNAME` / `BL_PASSWORD`) + `scripts/bl_session_env.sh --login --check` or `make bl-check` — [policies/bl-catalogue-session-harvest.md](../../policies/bl-catalogue-session-harvest.md). Browser-fleet profile **`bl-catalogue`** keeps reader sign-in for shelf-status and ordering research. Shelf/site lookup: `scripts/bl_search.py search "…" --local-first --skip-delivery N`. |
| **Order ahead** | Use Explore “Request” / reading-room basket; allow lead time for stacks fetch (especially IOR). |
| **What to bring** | Laptop, USB if copying permitted, pencil-only rules for special collections — check item-level restrictions. |

### Sites (record on every hold)

| Site | Role |
|------|------|
| **St Pancras** (London) | Main reading rooms — target for a normal research day |
| **Boston Spa** (W Yorks) | UKRR / deep store — many serials and retained titles; **~48 h delivery to London** if you pre-order; **not practical** for ad-hoc “same trip” unless already requested |
| **Kew** | **The National Archives** — FO, PROB, HO, CO, etc. — **not** BL; register: [research/tna-kew-holds-2026.md](../../research/tna-kew-holds-2026.md) |

Catalogue hits with storage site + practicality: [research/bl-catalogue-holds-2026.md](../../research/bl-catalogue-holds-2026.md). When adding a BL row to the queue, set `access.repository`, `access.site`, and `access.practical` per [sources/acquisition/README.md](../acquisition/README.md).

**Kew vs BL:** Published books and e-journals → **catalogue.bl.uk**. **FO** consular files → **Kew**. **IOR** manuscripts → **searcharchives.bl.uk** (British Library).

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
| **Persia / Tabriz / missions** | Anderson, Perkins, consular narratives; Persian press histories; **Wright (1977) full book** | [burgess-tna-persia.md](burgess-tna-persia.md) (IOR cross-refs); [kavkaz-berzhe.md](kavkaz-berzhe.md); § **Wright (1977)** below |
| **India Office** | Cormick, Burgess context (often **also** TNA) | IOR/L/PS/* in [burgess-tna-persia.md](burgess-tna-persia.md) |
| ***Kavkaz* newspaper** | Tiflis 1846–1918 — likely **East View** at UK universities; BL reading rooms spotted original | [kavkaz-berzhe.md](kavkaz-berzhe.md) |
| **Armenian / Julfa** | EAP digitised rare books (online); **Persian 2000 *Tarikh-e Jolfa*** as **published** book | [saginian.md](saginian.md); Shermazanean EAP already in [corpus](../corpus/shermazanean-1890-nivter/) |
| **Saginian / Nestorian** | ***Proche-Orient chrétien*** **t. 22 (1972)** — footnote (125) / Sarparast | [proche corpus](../corpus/proche-orient-chretien-1972-daoud-khan-saginian-seguinoff/reference.md); § below |
| **Elgood / medical Persia** | CUP 1951 — legal deposit or inter-library | [stump.md](stump.md) |
| **KBT / charities** | *Environmental Conservation* 5(1) 1978 on Science RR open shelves **(P) CC 30 -E(12)**; annual reports at Boston Spa | [david-john-lewis-kbt.md](david-john-lewis-kbt.md) |
| **Stump / Tehran medicine** | Mustawfi Persian **14773.ee.22**; Elgood 1951 at Boston Spa | [stump.md](stump.md) · [holds table](../../research/bl-catalogue-holds-2026.md) |
| **Libya / BMA** | Synge *Operation Idris* **YC.2016.a.2968**; Pelt 1970 **X.800/5153** | [david-john-lewis-libya.md](david-john-lewis-libya.md) |
| **Berzhe / AKAK** | *Akty* **1712.a.1** (vols 1–12) | [kavkaz-berzhe.md](kavkaz-berzhe.md) |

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

## BL acquisition list — Denis Wright (1977), *The English Amongst the Persians*

Queue row: `wright-1977-burials-british-persia-complete` (**partial** — needs **full** book bytes in `media/`). Remote PDF paths (IA, Bahai sample) are blocked; scout: [research/wright-1977-acquisition-scout-2026.md](../../research/wright-1977-acquisition-scout-2026.md).

| Field | Detail |
|-------|--------|
| **Title** | *The English amongst the Persians during the Qajar period, 1787–1921* (London: Heinemann, 1977) · **xv, 218 pp.** |
| **ISBN** | **0434878200** |
| **Catalogue** | [alma990073728520109251](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&search_scope=MyInst_and_CI&lang=en&docid=alma990073728520109251) |
| **Online at BL** | **No** e-book or full-text download — print + reading room only |
| **Order (St Pancras day)** | **X.800/26004** or **V 20308** — both **available**, ~**70 min** delivery ([holds table](../../research/bl-catalogue-holds-2026.md)) |
| **Reserve copy** | **77/15879** at **Boston Spa** — ~**48 h** to London; only if both St Pancras copies are unavailable |

### Before the visit

1. **Reader pass** current ([Using the Library](https://www.bl.uk/visit)).
2. **Sign in** to catalogue and add a St Pancras copy to the reading-room basket (`scripts/bl_session_env.sh --login --check` if guest lookup is not enough to request).
3. Confirm **copying rules** for Social Sciences / main reading room (personal camera usual for out-of-copyright secondary works — check on the day).

### Already in vault (skip unless re-verifying)

- **Ch. 7 “The World of Business”** (~pp. 94–100) — Edward and Charles Burgess narrative: [denis-wright-english-amongst-persians-burgess](../corpus/denis-wright-english-amongst-persians-burgess/reference.md).
- **1998 *Iran* burials article** (different work) — [wright-burials-british-in-persia](../corpus/wright-burials-british-in-persia/reference.md).

### Target pages on this visit

Work from the **printed book** pagination (not the old 7-page scan’s PDF page numbers).

| Priority | Printed pages / passage | Why |
|----------|-------------------------|-----|
| **P1** | **96–98** | Charles Henry Burgess and the **£30,000** embezzlement under Abbas Mirza (1836) — cited in [ebrahimian dissertation](../corpus/ebrahimian-vaqaye-ettefaqiyeh-dissertation-2020/reference.md) |
| **P1** | **1848 succession** | Edward as eyewitness to Nasir al-Din’s accession / “march to Tehran” — Griffiths thesis via Wright; locate chapter using **index** (“Burgess”, “1848”, “succession”) if not beside Ch. 7 |
| **P2** | **Bibliography + index** | Burgess, Bonham, Bethune, Campbell, Trebizond trade — cross-refs for [burgess-tna-persia.md](burgess-tna-persia.md) |
| **Queue close** | **Full volume** | If policy is whole-book `requires_pdf`: home scan of permitted pages is **not** enough — either **full-volume photography** where allowed, or **used copy** (ISBN above) → `manual/` → `media/` + `ingest_source.py` |

Excerpt workflow when shooting **selected folios** only: PNG per passage + `transcription*.md` / `translation*.md` + `reference.md` per [foreign-primary-excerpts](../../policies/foreign-primary-excerpts.md).

### After the visit

1. File images under `sources/corpus/denis-wright-english-amongst-persians-burgess/images/` (or a new full-book corpus slug if you ingested a complete PDF).
2. Update [burgess-tna-persia.md](burgess-tna-persia.md) and queue row notes; mark **partial** → **held** only when the **full** PDF is in `media/`.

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
| **IA (not viable)** | https://archive.org/details/proche-orient-chretien_1972_22 — item restricted; **Borrow not available** (2026-12-26); anonymous download **401**. Local LCPDF now filed; inner PDF still encrypted. |
| **Vault need** | **Genealogy target met:** excerpt PNGs + [corpus](../corpus/proche-orient-chretien-1972-daoud-khan-saginian-seguinoff/) (footnote 125 / Sarparast). Optional: readable **full t. 22** PDF or bound volume for volume-wide search — [page-capture-sufficient](../../policies/page-capture-sufficient.md). LCPDF container (encrypted): [`proche-orient-chretien_1972_22.lcpdf`](../../media/docs/internet-archive/saginian/proche-orient-chretien_1972_22.lcpdf). |
| **After visit** | If pursuing **additional** pages beyond the held excerpt, scan → `manual/` → corpus; `ingest_source.py` if a full PDF is obtained. No queue row for t. 22 (Dec 2026). |

People / narrative: [Daoud Khan Saginian](../../people/daoud-khan-saginian.md) · [saginian.md](saginian.md).

---

## Reference desk

- [Ask the Reference team](https://www.bl.uk/help/reference-services) if Explore and searcharchives both fail — provide transliterated and vernacular titles.
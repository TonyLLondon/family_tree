# FamilySearch Center — image playbook

**Acquisition queue:** [../acquisition/queue.yaml](../acquisition/queue.yaml) — filter `legacy_ref: sources/wishlist/familysearch-centre.md`.

Many **FamilySearch** films and **Deep Zoom** images are **not downloadable at home** (API/`curl` → **403** with “FamilySearch Center” messaging). Indexed metadata and **ARK** URLs still belong in corpus **`reference.md`**; **facsimiles** require a center visit or a signed-in browser relay per [policies/familysearch-session-harvest.md](../../policies/familysearch-session-harvest.md).

---

## Before you go

| Step | Detail |
|------|--------|
| **Find a center** | [familysearch.org/en/centers](https://www.familysearch.org/en/help/helpcenter/family-history-centers) — book if the location requires it. |
| **Sign in** | Use the same FamilySearch account you use for `fs_search.py` / bearer harvest. |
| **Prepare ARKs** | From wishlist tables or corpus `reference.md` — open each **Image ARK** in Chrome at the center. |
| **Capture** | Full-resolution **screenshot**, **Print to PDF**, or FS export if offered; prefer **PNG/PDF** over phone photos. |

---

## Vault workflow after a visit

1. Drop files in **`manual/`**, then move to **`sources/corpus/<slug>/images/`** (or **`media/docs/`** when no bundle yet).
2. Update **`reference.md`**: filename, date captured, transcriber, `verified: false` until double-checked.
3. Add **`source.yaml`** / ingest if the capture set is large enough to be a bundle.
4. Close or mark **`held`** on **`sources/acquisition/queue.yaml`** only when images + transcription are filed.

**Do not** treat index-only rows as finished — the project standard is **image-backed** transcription where the record decides tree links.

---

## Queue rows that need a center (representative)

| Priority | Item | Wishlist |
|----------|------|----------|
| P1 | Griffiths / Davies — Llywell & Conwil register **images** | [griffiths-davies-welsh-line.md](griffiths-davies-welsh-line.md) |
| P1 | Chile MORA — **6Y8R-3QPV**, **6RQ6-ZSQW** burial/marriage | [chile-mora-parish-films-fsc.md](chile-mora-parish-films-fsc.md) |
| P1 | **Pérez × Escobar** — Villa Alegre + Huerta parish matrimonios **~1910–1912** | [francisco-perez-soraida-marriage-1910.md](francisco-perez-soraida-marriage-1910.md) · § [Maule parish matrimonios](#maule-parish-matrimonios--pérez--escobar-19101912) below |
| P1 | Montagnon — Aubonne **1690s** baptisms (coll. **4138674**) | [montagnon-aubonne-registers.md](montagnon-aubonne-registers.md) |
| — | Glasscock — probate **centre-only** films | [glasscock-knecht-line.md](glasscock-knecht-line.md) |
| — | Saginashvili — catalog **765276** metric books (SLC or center) | [saginashvili-georgian-archives.md](saginashvili-georgian-archives.md) |

Search the queue: `legacy_ref` under `sources/wishlist/` plus keywords **FamilySearch**, **ARK**, **FSC** in the playbook file for that line.

---

## Maule parish matrimonios — Pérez × Escobar (~1910–1912)

**Tree:** [Francisco Antonio Pérez](../../people/francisco-antonio-perez-i350.md) × [Soraida / Zoraida Escobar](../../people/zoraida-escobar-i351.md). **Home FS closed** for civil index + indexed collection **1630787** — [synthesis](../../research/perez-escobar-marriage-fs-synthesis-2026.md). Parish reels below show **Image Restricted** at home (film shell loads; ARK pixels need a centre) — Dec 2026 probes in corpus.

| Commune | Catalog | Item | DGS | Film URL (centre browser) | Year band | Corpus |
|---------|---------|------|-----|---------------------------|-----------|--------|
| **Villa Alegre** | [52291](https://www.familysearch.org/search/catalog/52291) | **3** Matrimonios 1900-1935 | **7846517** | `/en/search/film/007846517` | **1900–1935** | [villa-alegre-parish-fs-coverage-2026](../corpus/villa-alegre-parish-fs-coverage-2026/reference.md) |
| **Huerta del Maule** | [52158](https://www.familysearch.org/search/catalog/52158) | **8** Matrimonios 1890-1914 | **7848227** | `/en/search/film/007848227` | **1890–1914** | [huerta-parish-fs-coverage-2026](../corpus/huerta-parish-fs-coverage-2026/reference.md) |

### Centre checklist

1. Sign in to FamilySearch (vault account).
2. Open each **film URL**; use **waypoint dropdown** if the default item is bautismos — select **Matrimonios** item (**3** / **8** above).
3. Navigate to registers **~1910–1912** (use volume spine/folio years on the scan; no home index for this search).
4. Search spreads for **Pérez** × **Escobar** / **Soraida** / **Zoraida** / **Pérez Avejares** / **Escobar Muñoz**.
5. Capture **both pages** of each candidate entry → `sources/corpus/villa-alegre-parish-fs-coverage-2026/images/` or `huerta-parish-fs-coverage-2026/images/` with filename `matrimonio-YYYY-perez-escobar-frame-NNNN.jpg` (or PDF).
6. Log **film image index** (`?i=` from URL), sample **ARK** (`3:1:3Q9M-…` from page source), and transcription in the parish **`reference.md`**.
7. **Negative pass:** If no matching entry in either commune for **1910–1912**, note dated negative in [francisco-perez-soraida-marriage-1910.md](francisco-perez-soraida-marriage-1910.md) and pursue [SRCEI civil acta](francisco-perez-soraida-marriage-1910.md#srcei--registro-civil--if-ordering-p1) (queue row `francisco-perez-soraida-marriage-srcei-maule`).

**Sample ARKs (home — restricted):** Villa Alegre `3:1:3Q9M-CSQN-Y95N-K` (`i=200`); Huerta `3:1:3Q9M-CSQK-99BN` (`i=50`) — for centre re-open only, not evidence until captured.

---

## When home session is enough

- **Indexed search** via `scripts/fs_search.py` (`catalog`, `records`, `detail`) — store record IDs in corpus.
- **Downloadable** films (e.g. some Chile civil images already in `media/`).
- **Centre-only** items: vault policy expects a **future center pass** or **fleet_evaluate** with credentials — see [familysearch-session-harvest.md](../../policies/familysearch-session-harvest.md) § image access.

---

## Pitfalls

| Issue | Response |
|-------|----------|
| Wrong collection / ARK | Match **collection id** and **indexed event date** before capturing. |
| Index vs register spelling | Transcribe **register** literally; note index variant in `reference.md`. |
| Tree vs evidence | FamilySearch Tree person IDs go in corpus as **secondary** identifiers only. |
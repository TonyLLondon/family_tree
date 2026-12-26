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
| P1 | Montagnon — Aubonne **1690s** baptisms (coll. **4138674**) | [montagnon-aubonne-registers.md](montagnon-aubonne-registers.md) |
| — | Glasscock — probate **centre-only** films | [glasscock-knecht-line.md](glasscock-knecht-line.md) |
| — | Saginashvili — catalog **765276** metric books (SLC or center) | [saginashvili-georgian-archives.md](saginashvili-georgian-archives.md) |

Search the queue: `legacy_ref` under `sources/wishlist/` plus keywords **FamilySearch**, **ARK**, **FSC** in the playbook file for that line.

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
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

## Reference desk

- [Ask the Reference team](https://www.bl.uk/help/reference-services) if Explore and searcharchives both fail — provide transliterated and vernacular titles.
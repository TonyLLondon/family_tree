# Wishlist — Addobbati (Zara / Nin): primary parchments & portals
**Acquisition queue:** [../acquisition/queue.yaml](../acquisition/queue.yaml) — filter `legacy_ref: sources/wishlist/addobbati-dazd-zkzd.md`.

Full **Latin text** of the **1745** Bergamo nobility instrument and the **1786** Bishop Stratik parchment is **not** in corpus—only summaries and citations in secondary work and the DAZd analytical inventory.

**Already in repo (secondary / inventory):**

- Granić 2014 (1817 Nin nobility list, Addobbati section, archive refs): [corpus/granic-2014-popis-plemenica-nina/](../corpus/granic-2014-popis-plemenica-nina/) — PDF `media/publications/zadar/Granic-2014-Popis-plemenica-Nina-1817.pdf`
- DAZd fond inventory (signatures, descriptions): [corpus/dazd-addobbati-family-fonds/](../corpus/dazd-addobbati-family-fonds/)

---

## Priority 1 — DAZd: certified copies / scans of parchments

**Holding:** Državni arhiv u Zadru (DAZd), **HR-DAZD-342** *Obitelj Addobbati*.

| Item | Signature | Note |
|------|-----------|------|
| 1745 Bergamo *publicum documentum originariae nobilitatis* (copy also ZKZd Ms. 910) | **kut. 1, sig. 46** (Granić prints br. 41) | The inventory lists the 6 September 1745 parchment as sig. 46; its sig. 41 is Simeone Addobbati's notes. Check both. Family coat of arms on instrument |
| 1786 Stratik — *Miles … militiae* / Lateran knight-count titles | **kut. 1, br. 7** | Latin parchment per inventory |

**Order copies**

- Requests / reception: https://www.dazd.hr/hr/posjetite-nas/rjesavanje-zahtjeva-prijamni-ured/11
- General form (PDF): https://www.dazd.hr/storage/Rješavanje%20zahtjeva/ZAHTJEV_OPĆI.pdf
- Fee schedule (PDF): https://www.dazd.hr/storage/Cjenik%20naknada%202022.pdf
- Contact: https://www.dazd.hr/hr/kontakt — **prijamni@dazd.hr**, **dazd@dazd.hr**

Quote **HR-DAZD-342**, kutija **1**, brojevi **46**, **41** and **7**. After receipt: ingest via `scripts/ingest_source.py` into `sources/corpus/` and link from relevant `people/*addobbati*.md`.

---

## Priority 2 — ZKZd: manuscript copy of 1745 instrument

**Holding:** Znanstvena knjižnica u Zadru — **Rukopisi, Ms. 910** (*Joanellus* copy; Granić fn. 37: fol. 1–5).

- Holdings overview: https://www.zkzd.hr/en/holdings
- Scanned **catalogue cards** (locate Ms. 910): https://www.zkzd.hr/hr/scanned-card-catalogues

Request digital images of the unit through library **Kontakt** (see site menu). Useful to compare with DAZd sig. 46.

Cards read 31 December 2026 for Ms. 382 (the regiment's diary), Ms. 205 (Addobbati papers, 451 leaves with family trees) and Ms. 130 (Pietro Addobbati, 1799): [card bundle](../corpus/zkzd-addobbati-manuscript-cards/reference.md).

---

## Priority 3 — Online discovery (metadata / occasional scans)

**ARHiNET** — search fond / units; some entries have digital attachments.

- Archival search: https://arhinet.arhiv.hr/search.aspx?TableId=1
- Filter or search: **Državni arhiv u Zadar**, **Addobbati**, **342** / **HR-DAZD-342**
- Help: https://arhinet.arhiv.hr/page.aspx?id=5 — **arhinet@arhiv.hr**
- Site sometimes returns **502**; retry later.

**DAZd vodič** — confirm signatures and hierarchy:

- https://vodic.dazd.hr/ — search *Addobbati* / *342*

**DAZd digital portal** — browse for newly digitized corpora (Addobbati fond not listed as of last sweep):

- https://www.dazd.hr/en/books — https://www.dazd.hr/hr/knjige

---

## Priority 4 — Related bundle (1792 Nin noble-council petition)

**DAZd 342, kut. 1, br. 5** — petition by Luigi, Salustio, Don Giovanni, sons of Daniele Addobbati, for admission to **Nin noble council** (1792). Worth ordering with Priority 1 if requesting a single shipment.

---

## Priority 5 — Nin municipal registers (council admission 1804)

**DAZd, Spisi Nina, *Libri consiliorum Nonae*, III**, fol. 28r.v, 78v–79 — brothers Pietro and Ivan Vicko admitted **24 June 1804** (Granić). Separate fond from family papers; order if proving Nin nobility line in primary register.

---

## Optional — Hrčak copy of Granić article

If the PDF in `media/publications/zadar/` ever needs a formal open-access URI: search *Popis plemića grada Nina* on https://hrcak.srce.hr/

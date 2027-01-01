# British Library catalogue holds — site & practicality (2026)

**Catalogue:** [catalogue.bl.uk](https://catalogue.bl.uk/) · CLI: `scripts/bl_search.py`  
**Manuscripts / IOR:** [searcharchives.bl.uk](https://searcharchives.bl.uk/) — see [tna-kew-holds-2026.md](tna-kew-holds-2026.md) for FO at Kew; IOR items are often **BL archives**, not this table.

**Map:** [sources/acquisition/index.md](../sources/acquisition/index.md) — this file is the BL **site** view, not a second queue.  
**Playbook:** [sources/wishlist/british-library.md](../sources/wishlist/british-library.md)

When recording a BL hit, always capture **storage site** (not just “held at BL”). London reading rooms are mostly **St Pancras**; much legal deposit and UKRR stock sits at **Boston Spa** (West Yorkshire) and must be **ordered ahead** (~48 h to London).

Delivery lookup **2026-12-26**: Primo `skipDelivery=N` via `scripts/bl_search.py`. Reconfirmed **2026-12-27** on a reader JWT (`make bl-check` / self-healing `--check`). Guest JWT was enough for shelfmark + site.

## Site key

| Site | Typical use |
|------|-------------|
| **St Pancras** (96 Euston Rd) | Same-day or short-lead reading-room delivery (~70 min on these records) |
| **Boston Spa** (Wetherby, W Yorks) | UKRR / deep store; **~48 h delivery to London** if pre-ordered |
| **Reading room terminal** | Licensed databases (e.g. Kavkaz Digital Archive) — no stack fetch |

**Practical** = whether a normal **St Pancras** research day is realistic without long lead time.

## Priority holds (catalogue context L)

| Target | Queue / wishlist | Alma / record | Shelfmark | Storage site | Practical at St Pancras? | Notes |
|--------|------------------|---------------|-----------|--------------|---------------------------|--------|
| **Elgood, *Medical History of Persia* (1951)** | `elgood-medical-history-persia-1951` | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990102232210109251) | **W91/4424** | **Boston Spa** | **No** for a casual same-day fetch — pre-order (~48 h to London) | Available. No full PDF in vault; P1 Stump/Persia medicine |
| **Elgood, *Medicine in Persia* (1934)** | [stump.md](../sources/wishlist/stump.md) | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990125027250109251) | **ORW.1986.a.4866** | **St Pancras** | Yes (~70 min) | Optional with Elgood 1951; 1934 is the London copy |
| **Kavkaz Digital Archive** | `kavkaz-digital-archive-eastview` | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma99217081518109251) | Terminal | Terminal | Yes (on-site DB) | Keyword sweeps — [kavkaz-berzhe.md](../sources/wishlist/kavkaz-berzhe.md) |
| **Keep Britain Tidy Group, *Annual report*** | [david-john-lewis-kbt.md](../sources/wishlist/david-john-lewis-kbt.md) | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990041238600109251) | **P.523/182.** | **Boston Spa** | **No** for casual visit | Prefer **LSE Brunner/4** (`djl-kbt-lse-brunner-annual-reports`) |
| **Ter Hovhaneants, *Patmut'iwn Nor Jughayu*** | `tarikh-e-jolfa-2000-persian` (substitute) | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990200898470109251) | **17030.cc.6** | **St Pancras** | Yes (~70 min) | Armenian ed. **already in vault**; BL only if supplementing |
| ***Proche-Orient chrétien* (ISSN)** | (excerpt held) | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990078784040109251) | **6850.605500** | **Boston Spa** | **No** for t. 22 (1972) | [bl-proche-orient-catalog-2026.md](bl-proche-orient-catalog-2026.md) — incomplete run 1987–1992 only |
| **Wright, *English amongst the Persians* (1977)** | `wright-1977-burials-british-persia-complete` | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990073728520109251) | **X.800/26004** · **V 20308** (St Pancras); **77/15879** (Boston Spa) | **St Pancras** (order either London copy) | Yes (~70 min) | **Available** (reconfirmed 2026-12-27). **No BL online full text** — reading-room capture or used purchase. Ch. 7 excerpt already in vault |
| **Mustawfi, *Sharḥ-i zindagānī-i man* (1945–)** | `mustawfi-sharh-zendegani-persian-full` | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990131521300109251) | **14773.ee.22** | **St Pancras** | Yes (~70 min) | Record format **3 v.** One holding, available. English Mazda translation: **no BL local hit** |
| Najm-Abadi, *Tārīkh-i ṭibb dar Īrān pas az Islām* (1974) | not queued: ends at the Mongol period, no Stump content | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990131582540109251) | **14753.b.38** (St Pancras) | St Pancras | — | 1962 *Tārīkh-i ṭibb-i Īrān* is at **14753.d.25** |
| ***Dānishnāmah-i Tihrān-i buzurg*** | `daneshnameh-tehran-bozorg-vol2-mohammadiyeh` | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990167736500109251) | **YP.2015.b.20** · **YP.2021.b.303** | **Boston Spa** | **No** for a casual same-day fetch — pre-order (~48 h) | Record contents list **jild 1–3**, including **vol. 2 Shemiranat**. Both Boston Spa copies available. Item-level volume barcodes were not in the Primo holding payload |
| **Synge, *Operation Idris* (2015)** | `djl-libya-operation-idris-synge` | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990174044810109251) | **YC.2016.a.2968** | **St Pancras** | Yes (~70 min) | Available |
| **Pelt, *Libyan Independence and the United Nations* (1970)** | [david-john-lewis-libya.md](../sources/wishlist/david-john-lewis-libya.md) | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990028131010109251) | **X.800/5153** (St Pancras); **A70/2344** (Boston Spa) | **St Pancras** | Yes (~70 min) | Order the London copy |
| ***Environmental Conservation* (ISSN 0376-8929)** | `djl-kbt-environmental-conservation-1978-full` | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990114585310109251) | **(P) CC 30 -E(12)** | **St Pancras** Science Reading Room **open shelves** | Yes (same day, open shelf) | Print run from 1974. Also Boston Spa **3791.415000**. Target: Lewis, “The Keep Britain Tidy Group”, 5(1): 56 (Spring 1978) |
| **Caucasian Archaeographical Commission, *Akty* (1866–1904)** | `berzhe-caucasian-archaeographical-commission` | [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990036373200109251) | **1712.a.1** | **St Pancras** | Yes (~70 min) | Original Tiflis set, vols 1–12. Archive Editions reprint + microfilm: [British Library catalogue](https://catalogue.bl.uk/nde/fulldisplay?context=L&vid=44BL_MAIN:BLL01_NDE&docid=alma990114038390109251) **YC.2001.b.481** · **Mic.F.786**, both St Pancras |

## Searched 2026-12-27 — no BL local holding

| Target | Queue / wishlist | Notes |
|--------|------------------|--------|
| Mustawfi English (Mazda 1997) | `mustawfi-qajar-history-english-mazda` | Reviews only in Primo Central; no BL book |
| Ebtehaj, *Khāṭirāt* (1991) | held: [ebtehaj-khatirat-abolhassan](../sources/corpus/ebtehaj-khatirat-abolhassan/reference.md) | No BL local hit; IA scan ingested |
| Kamareh'i diary (Shirazeh 2003) | `kamareh-i-diary` | No local hit |
| Yazdi, dentistry history | `yazdi-siri-tarikh-dandanpezeshki-iran` | No local hit |
| Persian 2000 *Tārīkh-e Jolfā* | `tarikh-e-jolfa-2000-persian` | Still unconfirmed; Armenian 1880–81 remains **17030.cc.6** St Pancras |
| Armen Saginian, *Thank You, America* (2022) | `armen-saginian-2022-full-pdf` | No local hit (reconfirmed 2026-12-31: title and ISBNs 9781669837923 / 9798369448427) |
| *History of 61 Infantry Brigade* (N&M) | `djl-61st-brigade-history-book` | ISBN 9781783310876 and title searches: no local hit |

## Satisfied in vault (do not re-order at BL)

| Material | Vault |
|----------|--------|
| Tehran Gazette / *Vaqaye-e Ettefaqiyeh* (NLIR 1373, 4 vols) | [sources/tehran-gazette-nlir1373.md](../sources/tehran-gazette-nlir1373.md) |
| Wright burials articles; Wright / Uffindell excerpts | `sources/corpus/wright-*`, `uffindell-*`, `denis-wright-*` |

## Maintaining this file

Re-run catalogue with `.venv/bin/python scripts/bl_search.py search "…" --local-first --skip-delivery N` and paste **shelfmark + site + availability** into the table above. `make bl-check` refreshes a reader JWT and logs in from `.env` if the profile is a guest.

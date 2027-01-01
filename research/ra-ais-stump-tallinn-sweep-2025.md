# Research — Rahvusarhiiv AIS/VAU sweep (Stump / Erbe Tallinn line)

**Date:** 2025-12-05  
**Method:** Public [AIS](https://ais.ra.ee/) catalog GET (`title=`, `refcode=`, `creator=`) + [Family Register](https://ais.ra.ee/en/content/family) + VAU login check (browser-fleet `family-tree` profile). No new corpus ingests.

**Family hub:** [stories/stump-thurgau-tallinn-baltic-line.md](../stories/stump-thurgau-tallinn-baltic-line.md) · [EBC 2005 digest](../sources/corpus/estonian-biographical-center-stump-report-2005/reference.md)

---

## Takeaways

1. **This is not an “Iran archive.”** Estonia holds the **Baltic household** (Marc/Olga/Étienne vitals, property, courts, gymnasium). The **Tehran** arc stays **IRDC + Persian sources**; the only Estonia↔Iran bridge in vault is **newspaper mourning lines** (e.g. Louise Stump **1910**, Étienne “in Teheran” — [DIGAR wishlist](../sources/corpus/erbe-baltic-digar-newspaper-urls/reference.md)).
2. **AIS search discipline:** `SearchForm[query]=Stump` matches substrings everywhere (`AI T-…`, `…iran…`). Use **`title=Stump`** (and `refcode=`) for catalog sweeps.
3. **Family Register (1926–1949)** has **no Tallinn `Stump`** rows; **11 Tallinn `Erbe`** rows are mostly **20th-century** branches (patronym **Eugen-Karl-Eberhard** / **Eugen-Eduard** — likely [Eugen Edmund Erbe](../people/eugen-edmund-erbe.md) descendants, not Olga’s 1868 household). Pre-1926 vitals remain **Dome parish books** (`TLA.237`), already summarized in EBC 2005.
4. **Fourteen catalogued units** name Marc/Olga Stump directly (courts, Tartu exams, genealogy card); **Dome register series** `TLA.237.2` (births **1834–1926**) is the canonical **primary** target for re-scanning baptisms beyond the EBC transcript.
5. **VAU session** unlocks **virtual reading room** ordering and **SAAGA** deep links (`dgs/_purl.php`); many Stump/Erbe hits are **not** full-text in AIS but **digitized on demand** in SAAGA.

---

## Marc François / Olga Caroline — direct AIS hits (`title=Stump`)

| Ref | Dates | Reading room | AIS view id (sample) | Notes |
|-----|-------|--------------|----------------------|--------|
| **EAA.402.2.24638** | 1865 | Tartu | [Estonian archives record](https://ais.ra.ee/en/description-unit/view?id=200250523875) | Marc **Tartu University** exam file — **not SAAGA**; **VAU copy order in draft** (Dec 2025) |
| **EAA.858.1.6674** | 1882–1885 | Tartu | — | **Tamberg** v. **Hofrat Mare Stump** & **Olga** (*injuriarum*) |
| **EAA.105.1.2432** | 1895 | Tartu | — | **Olga Stump** heirs / inheritance (Russian title) |
| **EAA.105.1.4532**, **.4572**, **.9261** | 1898–1900 | Tartu | — | **Mühlberg** v. **M. Stump** (tin workshop / repair costs) — EBC Tatari property |
| **EAA.2113.1.272** | 1900 | Tartu | — | Same Mühlberg dispute (**Jaan Poska** fond) |
| **EAA.105.1.12117** | 1893 | Tartu | — | Fire-safety charge vs **M. Stump** |
| **TLA.1211.1.243** | 1889 | Tallinn City | — | **Lehrer M. Stump** v. Lawrenowitsch & Ausmann (oral court) |
| **TLA.230.12.525** | 1873–1874 | Tallinn City | — | **Olga Stump** v. **Frese** siblings |
| **EAA.4918.1.1863** | 19th–20th c. | Tartu | SAAGA | **Törne** genealogy card “Stump, Sturm, Sturtz, Stürzver” |

Unrelated homonyms in same search: **Jaan Stump** (ERA maapank), **Saar–Stump** criminal sentence.

---

## Parish & address fonds (EBC “USED SOURCES” → AIS refcodes)

| Fond | AIS anchor | What EBC used |
|------|------------|----------------|
| **TLA.237** — Tallinn Dome (Toomkogudus) | Archive + series | Baptisms, marriages, parishioner books **1863–1926** |
| → **TLA.237.2** | *Sündide, abielude ja surmade registreerimise raamatud* **1834–1926** | Étienne **1880** baptism; Marc/Olga marriage **1868** |
| → **TLA.237.13** | *Kommunikanten* **1834–1940** | Holy Communion **1881** (EBC) |
| **TLA.1376** — Address bureau | **Majaraamatud** **1879–1945** | Stu–Sud lists (Marc **Mere** / **Tatari**) |
| **EAA.101** — Nikolai I Gymnasium | Archive **1804–1918** | Marc **Oberlehrer** French; no personal service file before **1894** (EBC) |

EBC cited **Ministry of Internal Affairs fond 131** for parishioner registers; in current AIS **`EAA.131`** is **Lihula** court — use **TLA.237** + population registers instead.

---

## Family Register (`/en/content/family/search`)

| Query | Result |
|-------|--------|
| `last_name=Stump` (all) | 3× **Stumpe**, Tartu, **1909–1913** only |
| `last_name=Stump&admin_unit=10990372` (Tallinn linn) | **No results** |
| `last_name=Erbe&admin_unit=10990372` | **11 results**; e.g. **Eugen-Karl-Eberhard Erbe** b. **1897** → **TLA.1483.1.12** with SAAGA frames; **Marie-Agnes-Elisabeth Erbe** b. **1861** → **TLA.1483.1.184** |

**API shape:** `GET /en/content/family/search?last_name=…&first_name=…&birth_date=…&admin_unit=…`  
**Digitized frames:** `https://www.ra.ee/dgs/_purl.php?shc=<refcode>:<frame>`

---

## Iran / Persia on RA.EE (negative for Stump line)

| Search | Outcome |
|--------|---------|
| `SearchForm[query]=Iran` / `Persia` / `Teheran` | Overwhelming **substring noise** (engineering refs, `AI T-…`) |
| `creator=Välisministeerium` + `Persia` | Fonds **ERA.957**, **ERA.5775**, **ERA.R-1970** — diplomacy, not family names |
| AIS **content** full-text (`/en/content`) | Needs in-browser form submit; not completed this pass |

**ERA.5775** (*Välisministeerium* **1918–2024**) lists reading room **Virtuaalne uurimissaal** — use **VAU** for remote digitized access, not for Stump genealogical proof.

---

## Already in vault (do not re-pay EBC for)

- Parish digest, children, property narrative: [estonian-biographical-center-stump-report-2005](../sources/corpus/estonian-biographical-center-stump-report-2005/)
- Olga death **15 Oct 1894**: [erbe-baltic-digar-newspaper-urls](../sources/corpus/erbe-baltic-digar-newspaper-urls/) (*Revalsche Zeitung*)

---

## Progress log

| Date | Action |
|------|--------|
| 2025-12-05 | **SAAGA harvest** — [toerne-stump-genealogy-card-eaa-4918-1-1863](../sources/corpus/toerne-stump-genealogy-card-eaa-4918-1-1863/) (20 PNG frames). Runner: [projects/ra_harvest](../projects/ra_harvest/README.md). |
| 2025-12-05 | **VAU draft** (3 lines, copy order €0.80/image, genealogical purpose): **EAA.402.2.24638**, **EAA.105.1.2432**, **EAA.2113.1.272** — awaiting **Compose** + payment in VAU ([draft](https://www.ra.ee/vau/index.php/en/order/index?scope=clientDraft)). |
| 2026-03-30 | **FamilySearch** Dome images already in [media/docs/tallinn-stump/](../media/docs/tallinn-stump/) + corpus bundles (`1868-marriage-*`, `1880-baptism-etienne-*`, …). |

## Acquisition paths & open gaps (priority)

1. **VAU** — user **Compose** + pay the three draft copy orders; add phone on VAU account if prompted.
2. **TLA.237.2** in AIS — check which marriage/birth volume is SAAGA-digitized (if any) for RA-native scans beyond FamilySearch.
3. **Court packet** — **EAA.858.1.6674** (Tamberg v Marc & Olga) not yet ordered.
4. **DIGAR** — **Louise Stump** obit **1910** for Moscow / **Teheran** mourners.
5. Transcribe **Törne card** frames for any Stump lines that touch Tallinn.

---

## AIS URLs (bookmark)

- Stump title search: <https://ais.ra.ee/en/description-unit/search?title=Stump&size=100>
- Dome church fond: <https://ais.ra.ee/en/description-unit/search?refcode=TLA.237&size=50>
- Gymnasium fond: <https://ais.ra.ee/en/description-unit/search?refcode=EAA.101&size=30>
- Foreign ministry: <https://ais.ra.ee/en/description-unit/view?id=223705650103>
- Family register Erbe / Tallinn: <https://ais.ra.ee/en/content/family/search?last_name=Erbe&admin_unit=10990372>
## Newspaper search for Étienne's departure, December 2026

Question: when did [Étienne](../people/etienne-stump.md) leave Tallinn (1898–1904)?

- `dea.digar.ee` answered a plain request for its crawling rules with HTTP 403 and a bot check. Searching stopped there, under [automated-source-access](../policies/automated-source-access.md).
- The library's [text-access page](https://digilab.rara.ee/en/tools/access-to-dea-texts/) offers the article texts through an R environment that requires an approved data request. No open route was found.
- **Status: blocked.** Open gap unless the library grants data access.

## Lausanne directories after 1922

Scriptorium highlight crops for the 1923–1925 *Indicateur vaudois* volumes and for the 1940s and 1950s volumes showed no *Stumpf-Bottin Henriette* line. Highlights may not show every match on a page.

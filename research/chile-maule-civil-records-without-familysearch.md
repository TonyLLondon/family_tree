# Chile Maule civil records — without FamilySearch

Working memo for **Cerpa / González / Pérez / Escobar** Gen 4→5. **Primary path (this household):** the **Chanco combined index** on disk (`media/docs/chile-chanco/index-nacimientos-1885-1932/`, 714 pp., DGS 004702560) + **FamilySearch register volumes** on catalog **14290** where they exist. **SRCEI certificate orders** would settle parentage fastest but are **[not pursued](../sources/wishlist/chanco-srcei-certificate-orders.md)** — documented there for reference only.

## 1. Local index film (no FS API)

The full index is in the repo. Letter sections interleave **nacimientos → matrimonios → defunciones**; births and marriages for the same letter are on **different film pages**.

| Section | Film pages (approx.) | Notes |
|---------|---------------------|--------|
| **C nacimientos** (Album 2) | 518–522 | 1918 → 1905; Cerpa González children |
| **C nacimientos** (earlier years) | 193–198 | 1901 → 1891; bare **Cerpa** + **Cerpa Garrido** |
| **C matrimonios** | ~365 | Francisco × Ana Delia, entry **59** |
| **G matrimonios** | ~384–385 | Bride line **González Torres, Rosalía** (entry **57**); Santiago × Imperatriz Garrido (entry **8**, 1900) |
| **G nacimientos** | ~174–179, **191–196** | 1909 → 1891; many **González** — no **González Torres, Ana Delia** birth line yet |

Read pages with vision or tone-curve crops; do **not** need FS to search the index.

## 2. Acquisition queue (Dec 2026)

| Queue id | Target |
|----------|--------|
| `chanco-ana-delia-gonzalez-birth-1889-267` | Nac. **1889/267** libro **3** — FS **blocked** (film gap) |
| `chanco-francisco-cerpa-marriage-acta-1909` | Mat. **1909/59** — FS **blocked** (register not digitized) |
| `chanco-francisco-cerpa-birth-libro3-1887` | Groom birth homonyms — **partial** on FS |
| `francisco-perez-soraida-marriage-1910-parral-linares` | Pérez × Escobar — **open** |

See [`sources/acquisition/queue.yaml`](../sources/acquisition/queue.yaml).

## 3. Order register copies (SRCEI)

Indexed acta numbers are enough to request **copia de inscripción** for genealogy.

| Priority | Circunscripción | Tipo | Año | Nº inscrip. | Libro | Person(s) | Index source |
|----------|-----------------|------|-----|-------------|-------|-----------|--------------|
| **P1** | Chanco | Nacimiento | 1889 | 267 | 3 | **Ana Delia González** (padres Alejandro González × Toribia Torres) | Index only; FS browse **gap** ML28 **`--pos` 59→61** ([audit](../research/chanco-acta-image-audit-2026.md)) |
| **P1** | Chanco | Matrimonio | 1909 | 59 | 1 | Francisco Cerpa × Ana Delia González | film p. ~365 |
| **P1** | Chanco | Matrimonio | 1909 | 57 | 1 | Rosalía González Torres × Francisco Cerpa (bride index) | film p. ~384 |
| **P1** | Chanco | Matrimonio | 1900 | 8 | 1 | Santiago Cerpa × Imperatriz Garrido | film p. ~385 |
| **P2** | Chanco | Nacimiento | 1900 | 182 | 1 | Juan de Dios **Capa Garrido** (verify — **not** Cerpa) | film p. ~193 |
| **P2** | Chanco | Nacimiento | 1900 | 292 | 1 | Lucinda del Carmen Cerpa | film p. ~193 |
| **P3** | Chanco | Nacimiento | 1891 | 1 | — | Eulogio Cerpa | film p. ~198 |
| **P3** | Chanco | Nacimiento | 1892 | 46 | — | José María Segundo Cerpa | film p. ~197 |

**How to order (from UK):**

1. **Portal:** [Registro Civil — certificados](https://www.registrocivil.gob.cl/) · genealogical extracts where policy allows (motivo: antecedentes / árbol genealógico). Wiki pointer: [Ministerio de las Culturas — Archivo Histórico RC 1885–1981](https://www.monumentos.gob.cl/monumentos/monumentos-historicos/documentos-emitidos-anos-1885-1981-contenidos-en-el-archivo-historico-del-registro-civil-e-identificacion).
2. **Oficina:** Circunscripción de **Chanco** (Cauquenes, Maule) — cite **tipo, año, número de inscripción, libro** from the index.
3. **Archivo Regional del Maule** (Talca): `archivoregionaldelmaule@archivonacional.gob.cl` — for volumes not digitised or duplicate books.

Marriage actas **59/1909** and **8/1900** name **both spouses’ parents and ages** — that resolves Francisco’s father (Santiago vs Fabián) without FS.

## 4. Vault corpora already captured (secondary)

These bundles hold transcribed or collaborative-tree data; they do **not** replace Chanco actas but orient the search:

| Bundle | Use |
|--------|-----|
| [chile-cerpa-line-extension-2026](../sources/corpus/chile-cerpa-line-extension-2026/) | **Francisco Cerpa × Bersabé Villegas** (Abraham b. 1890); **Francisco Cerpa Fernandez** d. 1895 — **generation above** I348, not his parents |
| [chanco-index-cerpa-gonzalez-marriages-1900-1909](../sources/corpus/chanco-index-cerpa-gonzalez-marriages-1900-1909/) | Marriage index facsimiles |
| [1879-baptism-francisco-antonio-perez-parral](../sources/corpus/1879-baptism-francisco-antonio-perez-parral/) | Parral parish — father **Manuel Jesús**, not tree’s Tránsito |
| [chile-escobar-lineage-extension-2026](../sources/corpus/chile-escobar-lineage-extension-2026/) | Escobar trunk to 1746 |
| [chile-perez-line-extension-2026](../sources/corpus/chile-perez-line-extension-2026/) | Valentin Pérez × Rosario González line |

**Tree (Dec 2026):** `I348` **no** proved birth acta; ML28 **pos 35** inscrip. **125** = **Olga Rosa Fuentes** **1889** ([audit](../research/chanco-acta-image-audit-2026.md)). **F267** (Juan de Dios × Rosa Mercedes) **unconfirmed** — **1909 matrimonio acta 59** + register sweep.

## 5. Parral line (Pérez / Escobar)

**FS catalog:** [96022](https://www.familysearch.org/search/catalog/96022) — *Registros civiles, 1885–1932*, Parral. **Nacimientos** browse ends ~**1901–1902**; **1910–1925 birth index** on DGS **4702604** (home fetch; Laurencia **Libro 1 / inscrip. 532** — [parral-index-nacimientos-1910-1925](../sources/corpus/parral-index-nacimientos-1910-1925/reference.md)). Register gap as Chanco for **1912** acta image — [parral-fs-register-coverage-2026](../sources/corpus/parral-fs-register-coverage-2026/reference.md).

**In repo:** [1879 baptism index](../sources/corpus/1879-baptism-francisco-antonio-perez-parral/) (father **Manuel Jesús** vs tree **F252**); [Manuel Pérez d. 1890](../sources/corpus/manuel-perez-death-1890/) (Valentin filiation); parish **34263** / **17546** coverage logs (Dec 2026).

**Parish FS caps (Dec 2026):** Parral **matrimonios** browse → **1904** ([parral-parish-fs-coverage-2026](../sources/corpus/parral-parish-fs-coverage-2026/reference.md)); Linares **matrimonios** → **1903** ([linares-parish-fs-coverage-2026](../sources/corpus/linares-parish-fs-coverage-2026/reference.md)). Civil inverted index on DGS **4702604** has **no 1910–11** matrimonio line ([map](../sources/corpus/parral-matrimonio-index-dgs-map-2026/reference.md)). Adjacent **Yerbas Buenas** DGS **4702605** indexes **P** and **E** matrimonios through **~1912** (frames **359**, **329**) but **no Francisco Pérez × Escobar** there ([yerbas-buenas-fs-coverage-2026](../sources/corpus/yerbas-buenas-fs-coverage-2026/reference.md)). Same negative on **San Javier**, **Nirivilo**, and **Villa Alegre** combined indexes (Dec 2026) — commune table [linares-dept-fs-marriage-index-gaps-2026](linares-dept-fs-marriage-index-gaps-2026.md). Sweep synthesis: [perez-escobar-marriage-fs-synthesis-2026](perez-escobar-marriage-fs-synthesis-2026.md).

Non-FS: **SRCEI** plantillas only — [francisco-perez-soraida-marriage-1910](../sources/wishlist/francisco-perez-soraida-marriage-1910.md); [chanco-srcei-certificate-orders](../sources/wishlist/chanco-srcei-certificate-orders.md) (**59/1909**). Centre visits **not pursued**.

### Home access still open (Dec 2026)

| Lead | What you can still pull |
|------|-------------------------|
| **Chanco index (local)** | `media/docs/chile-chanco/` — groom **Francisco** birth line; bride **Ana Delia** on **G nacimientos** (~pp. 160–172); any **Cerpa** / **González** rows → order numbers for FS browse where volumes exist |
| **Chanco FS browse** | **Matrimonio 1900** acta in [chile-santiago-cerpa-chanco-2026](../sources/corpus/chile-santiago-cerpa-chanco-2026/); **birth actas** on **MLK2-GP6** (**1888** band swept, no groom Francisco); **nacimientos libro 3** after index **“Al libro N° 3”** on p. **192** ([chanco-cerpa-birth-actas-2026](../sources/corpus/chanco-cerpa-birth-actas-2026/)) |
| **Parral civil ≤~1902** | Catalog **96022** birth/matrimonio registers when index gives año + inscrip. — disambiguate **Francisco Antonio** pre-1912 |
| **Parral DGS 4702604** | **Nacimientos** inverted index **1910–1925** (home `fetch`); more **defunciones** / nacimientos letters if child deaths or siblings needed |
| **Yerbas Buenas** | DGS **4702605** matrimonio **P** **[359](../sources/corpus/yerbas-buenas-fs-coverage-2026/images/matrimonio-p-1910/frame-00359.jpg)** and **E** **[329](../sources/corpus/yerbas-buenas-fs-coverage-2026/images/matrimonio-e-1910/frame-fetch-00329.jpg)** read — **not** Francisco × Escobar; try other Maule communes |
| **Pérez filiation** | [manuel-perez-death-1890](../sources/corpus/manuel-perez-death-1890/), [valentin-perez-death-1892](../sources/corpus/valentin-perez-death-1892/) — civil/parish already partly held |
| **Escobar / Sofanor** | Indexed **Soraida** parents on **6ZH2-ZBRV**; push **Sofanor** baptism/marriage on Linares/Parral FS **index + open films** (not 403) |
| **Secondary** | [fs-tree-perez-cerpa-chile](../sources/corpus/fs-tree-perez-cerpa-chile/reference.md) — hints only |

**Blocked from home without new film:** Parral **matrimonio ~1910–11** (index gap); Chanco **matrimonio 59/1909** register; **1912** Parral/Chanco birth **register** images; parish facsimiles that return **403** on `fetch`.

## 6. Next index passes (local only)

- [x] **C nacimientos** pp. **191–198**, **518–522** — no groom **Francisco** hit ([log](../sources/corpus/chanco-index-pass-francisco-ana-2026/reference.md))
- [x] **G nacimientos** pp. **174–179**, **191–196** — no **González Torres / Ana Delia** birth hit ([log](../sources/corpus/chanco-index-pass-francisco-ana-2026/reference.md))
- [x] ~~**G** pp. **160–172**~~ — **not G section** (D/E/F); closed as wrong slice
- [x] ~~**C** pp. **188–190**, **199–202**~~ — **not C section** (J/L); **libro 2/3** notes on pp. **192**, **198** still matter for out-of-index volumes
- [x] **FS catalog 14290:** **no** digitized *Nacimientos* **1904–1932** — **1912** actas **65/82** not browsable ([coverage](../sources/corpus/chanco-fs-register-coverage-2026/reference.md))
- [x] **FS browse:** index **1898/131** (Isabel Cerpa) — acta on FS ([chanco-cerpa-birth-actas-2026](../sources/corpus/chanco-cerpa-birth-actas-2026/reference.md)); **1891/1** Eulogio/Nicolás image pulled
- [x] **FS browse:** ML28-GPD scout **pos 180–200** + DGS **4701059** samples — no groom **Francisco** on spreads; DGS path works ([actas corpus](../sources/corpus/chanco-cerpa-birth-actas-2026/reference.md))
- [x] **Libro 2/3** index annotations mapped — **register** volumes 2–3 ([actas corpus](../sources/corpus/chanco-cerpa-birth-actas-2026/reference.md)); **no Cerpa / Francisco** row with index libro **2** on pp. **191–198**, **518–522**
- [x] Browse FS **nacimientos libro 3** — **I348:** ML28 **pos 35** **rejected** (inscrip. **125** / **1889** Fuentes). **I349:** **1889/267** gap (**pos 59–61**) · [audit](../research/chanco-acta-image-audit-2026.md). **Pending:** matrimonio **59/1909**; Cerpa birth on **libro 3**; recover Ana Delia **págs. 90–91**.
- [x] **CLI fixes:** `films 14290`, `browse --chile`, **`browse --pos`** = FS 1-based offset, `token-fleet` for cookie harvest
- [x] **FS index caveat:** persona **Q24R-TZ42** (Francisco×Bersabé Abraham) points at **1898** acta — see [chanco-cerpa-birth-actas-2026](../sources/corpus/chanco-cerpa-birth-actas-2026/reference.md)
- ~~SRCEI matrimonio 59/1909~~ — [wishlist only](../sources/wishlist/chanco-srcei-certificate-orders.md) (not pursued)

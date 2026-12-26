# Acquisition frontier (P1)

Hand-picked from [`sources/acquisition/queue.yaml`](../sources/acquisition/queue.yaml) — **open** rows with `priority: P1` only. Regenerate by reading the queue; no script.

**As of:** 2026-12-26 · **86** outstanding rows total (`76` open · `6` partial · `4` blocked).

**Remote** = practical agent path without Kew visit, FSC film, or retail: **IA** (Internet Archive borrow/download), **TNA** (Discovery viewer / catalogue download when API up), **FS** (`fs_search` / home browse), **portal** (DAZD, Arolsen, archivommdh, etc.).

**Browser:** vault acquisition uses **browser-fleet** (`mcpbundles local call browser-fleet …`), not harness `preview_*` — [policies/browser-fleet-vault.md](../policies/browser-fleet-vault.md). Some IA items are restricted with **no Borrow** — use BL playbook ([british-library.md](../sources/wishlist/british-library.md)).

| `id` | Title | Playbook | Remote |
|------|--------|----------|--------|
| `tna-fo-749-34-cormick-tamar-marriage-1850` | TNA FO 749/34 — Tabriz marriage register f.1 | [saginian.md](../sources/wishlist/saginian.md) | **TNA** Discovery (usually not digitised) |
| `saginashvili-georgian-archives-remote-query` | Georgian archives — finding aids | [saginashvili-georgian-archives.md](../sources/wishlist/saginashvili-georgian-archives.md) | **Portal** archive.gov.ge |
| `burgess-tabriz-consulate-vital-registers` | TNA FO 451 — Tabriz vital registers | [burgess-tna-persia.md](../sources/wishlist/burgess-tna-persia.md) | **TNA** Discovery |
| `elgood-medical-history-persia-1951` | Elgood — *Medical History of Persia* (1951) | [stump.md](../sources/wishlist/stump.md) | Snippet only; full = library/CUP |
| `naturalisation-papers-glasscock-knecht` | Naturalisation papers (Glasscock / Knecht) | [glasscock-knecht-line.md](../sources/wishlist/glasscock-knecht-line.md) | **TNA** — George **held** ([corpus](../sources/corpus/knecht-george-naturalisation-1864/)); Charles **HO 1/157/6219** (`C7315436`) digitised |
| `abraham-glasscock-bishops-stortford-registers` | Abraham Glasscock — Bishop's Stortford registers | [glasscock-knecht-line.md](../sources/wishlist/glasscock-knecht-line.md) | **FS** / county RO catalogs |
| `roche-catherine-dublin-baptism-c1841` | Catherine Mary Roche — Dublin RC baptism ~1841 | [roche-knight.md](../sources/wishlist/roche-knight.md) | **Portal** Irish Genealogy / NLI |
| `addobbati-dazd-parchments-1745-1786` | DAZD — Addobbati parchments | [addobbati-dazd-zkzd.md](../sources/wishlist/addobbati-dazd-zkzd.md) | **Portal** DAZD + ZKZd |
| `lanfranchi-santa-1707-birth-paleography` | Lanfranchi — Santa 1707 birth re-read | [lanfranchi-doriceo-zara.md](../sources/wishlist/lanfranchi-doriceo-zara.md) | **Portal** DAZD / Antenati |
| `riccardo-arolsen-follow-up` | Riccardo — Arolsen after S-1920 | [riccardo-zerauschek-iro-trieste-hnk.md](../sources/wishlist/riccardo-zerauschek-iro-trieste-hnk.md) | **Portal** arolsen-archives.org |
| `djl-61st-brigade-history-book` | History of 61 Infantry Brigade 1944–1945 | [david-john-lewis-military.md](../sources/wishlist/david-john-lewis-military.md) | Retail / library |
| `djl-kbt-environmental-conservation-1978-full` | KBT — *Environmental Conservation* 1978 | [david-john-lewis-kbt.md](../sources/wishlist/david-john-lewis-kbt.md) | **IA** / publisher grep |
| `djl-libya-fo1015-district-files` | TNA FO 1015 — Tripolitania | [david-john-lewis-libya.md](../sources/wishlist/david-john-lewis-libya.md) | **TNA** Discovery |
| `chanco-francisco-cerpa-marriage-acta-1909` | Chanco matrimonio 1909 n. 59 | [chanco-srcei-certificate-orders.md](../sources/wishlist/chanco-srcei-certificate-orders.md) | **FS** browse + repo index |
| `francisco-perez-soraida-marriage-1910-parral-linares` | Francisco Pérez × Soraida Escobar marriage | [francisco-perez-soraida-marriage-1910.md](../sources/wishlist/francisco-perez-soraida-marriage-1910.md) | **FS** index DGS (Yerbas/Parral) |
| `helia-italian-embassy-roster-caja-271` | Archivo Nacional — Italian embassy roster | [helia-cerpa-perez-chile.md](../sources/wishlist/helia-cerpa-perez-chile.md) | Finding aids online; caja = archive |
| `montagnon-aubonne-baptisms-1690s-fsc` | Montagnon — Aubonne baptisms 1690s | [montagnon-aubonne-registers.md](../sources/wishlist/montagnon-aubonne-registers.md) | **FS** index; images often FSC |

## Partial + blocked (not P1 but active)

| Status | `id` | Remote | Note |
|--------|------|--------|------|
| `partial` | `boara-dazd-sv-sime-parish-registers` | **Portal** DAZD | Marriage **1849** in [corpus](../sources/corpus/boara-carobbi-sv-sime-marriage-1849/); baptisms/deaths still on [INV.1528 MKR / 2061 MKM](dazd-sv-sime-scout-2026.md) |
| `partial` | `proche-orient-chretien-1972-vol22-full` | **Portal** / ILL | IA borrow N/A; BL **6850.605500** has no 1972 on shelf — [bl-proche-orient-catalog-2026.md](bl-proche-orient-catalog-2026.md); Dialnet / NYPL \*ZAN-1540 |
| `partial` | `armen-saginian-2022-full-pdf` | **IA** grep | Chapter facsimiles held |
| `partial` | `wright-1977-burials-british-persia-complete` | **IA** / Hathi | Excerpt held |
| `partial` | `mustawfi-sharh-zendegani-persian-full` | **IA** / DLI | DLI slice held |
| `partial` | `savushun-full-text-ia` | **IA borrow** | `savushunnovelabo00dani` — restricted; ~20 MiB |
| `blocked` | `tarikh-e-jolfa-2000-persian` | — | BL playbook |
| `blocked` | `probate-familysearch-centers-only` | FSC | — |
| `blocked` | `chile-mora-isabel-burial-1877-fsc-image` | FSC | — |
| `blocked` | `chile-mora-ignacio-isabel-marriage-1818-fsc-image` | FSC | — |
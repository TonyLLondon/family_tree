# Chanco — FamilySearch register coverage (catalog 14290)

**Date:** Nov 2026 · **Method:** MCP browser on [catalog 14290](https://www.familysearch.org/en/search/catalog/14290) (100 films/page). CLI: `fs_search.py films 14290` (catalog **item** API); browse with **`--chile`** or **`--collection 1630787`**.

**Browse waypoints (Chanco civil, cc=1630787):**

| Register span | Waypoint context | DGS (catalog) |
|---------------|------------------|---------------|
| Nacimientos 1888–1892 (+ mat/def same roll) | `ML28-GPD:125170701,125827302,125984601` | 4702843 |
| Nacimientos 1895–1899 | `MLK2-GP6:125170701,125827302,125206601` | 4701886 |
| Combined index | `MLKB-PTL:125170701,125827302,125262001` | 004702560 |

Direct page JPEG (no ARK): `fs_search.py fetch 'dgs:004701059.004701059_00001'` (Nacimientos **1885–1888**, DGS **4701059**).

## Nacimientos (birth registers) — what is online

Latest **standalone or bundled** *Nacimientos* rows on the catalog:

| DGS | Catalog label |
|-----|----------------|
| 4702844 | Nacimientos **1899, 1901–1903** (ítems 1–4) — same roll as Matrimonios 1901 |
| 4701886 | Nacimientos **1895–1899** (ítems 2–6) |
| 4699344 | Nacimientos **1892–1894** |
| 4702843 | Nacimientos **1889–1892** (ítems 2–5) |
| 4701059 | Nacimientos **1885–1888** |

**Not on catalog (Nov 2026):** any *Nacimientos* volume for **1904–1932**, including **Año 1912** libro **1** (inscrip. **65**, **82** for Manuel Antonio and Juana de Dios **Cerpa González** on the combined index, film p. **520**).

Indexed civil search (`records --surname cerpa --birth-year 1912 --birth-place chanco`) does **not** surface Miguel/Juana Chanco actas.

## Implication

Parents on the **1912 child actas** (confirm Francisco × Ana Delia filiation and groom’s age/parents) are **not** obtainable via FamilySearch browse until SRCEI or a future digitization. The **combined index** (DGS 004702560) still gives año + inscrip. for orders — see [wishlist](../../wishlist/chanco-srcei-certificate-orders.md) (**not pursued**).

## What still works on FS

| Target | FS path |
|--------|---------|
| Groom/bride **1909 marriage index** | Index film 004702560 · [chile-francisco-cerpa-marriage-1909](../chile-francisco-cerpa-marriage-1909/reference.md) |
| **1900** matrimonio acta (Santiago × Emperatriz) | DGS waypoint on 4702852 group · [chile-santiago-cerpa-chanco-2026](../chile-santiago-cerpa-chanco-2026/reference.md) |
| **Pre-1904** nacimientos registers | Browse items on DGS above once index supplies año + inscrip. |
| **1909 matrimonio register** | **Not digitized** (same gap as 1912 nacimientos) |

## Matrimonios digitization cap

Latest **Matrimonios** row on catalog **14290** (Dec 2026 scout): **1902–1903** (ítems 4–5; DGS **4702852** family). **No** *Matrimonios* item for **1904–1909** — **1909** inscrip. **59** (Francisco Cerpa × Ana Delia) is **index-only** on FS until SRCEI / regional archive or a new film upload.

**Agent:** re-run `fs_search.py films 14290` periodically; do not expect home browse for **matrimonio 59/1909**.

## Checked again, 31 December 2026

The catalogue list for 14290 is unchanged: the last civil marriages are 1902–1903, so entry 59 of 1909 is still not online.

**Parish registers of San Ambrosio, Chanco, 1781–1908** (catalogue 59045) are a second route that had not been used. They stop short of 1909 for marriages, but the baptisms cover the years when both spouses were probably born.

| Volume | DGS |
|---|---|
| Baptisms 1881–1888 | 7848206 |
| Baptisms 1888–1895 | 7846620 |
| Baptisms 1895–1904 | 7848207 (items 1–3) |
| Marriages 1872–1903 | 7848209 |
| Marriages 1903–1906 | 7848210 (item 1) |
| Marriage papers, in volumes to 1896–1899 | 7846829–7846846 |

Index searches for the marriage, for Ana Delia González at Chanco (1883–1895) and for a Francisco Cerpa baptised there gave no match for either spouse. One near miss is Francisco Javier, son of Francisco Cerpa and Betsabé, born in October 1894 and baptised on 30 June 1895 (`6DH4-VF58`). He would have been 14 in 1909. A search for children of Alejandro González and Toribia Torres at Chanco, repeated on 1 January 2027, gave none.

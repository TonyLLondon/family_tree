# Pérez × Escobar — FamilySearch Tree API lead (agent route)

**Date:** 27 Dec 2026 · **Method:** browser-fleet profile **`familysearch`**, in-tab `fetch` to `https://api.familysearch.org/platform/tree/persons/{id}` with Bearer from `fssessionid` (not a user visit; same pattern as `familysearch_session_fleet.py` auth checks).

## Why this route

Home **indexed civil** and **inverted-index** sweeps for **~1910–1912** were negative. **Parish pixels** are custodian-restricted at home. The Tree API is still an **agent** channel: contributor notes and parent links often cite **libro / inscripción** before actas appear in 1630787.

## IDs (from Laurencia `GJ1B-GS3`)

| Role | Tree person ID | Name (Tree) |
|------|----------------|-------------|
| Laurencia (anchor) | **GJ1B-GS3** | Laurencia Del Carmen Perez Escobar |
| Father | **GW1Q-H7J** | Francisco Antonio Pérez Avejares |
| Mother | **GWB4-RBJ** | Soraida del Carmen Escobar Muñoz |

**Correction:** `GJ1B-GS3` is Laurencia’s Tree id (see [laurencia-perez-escobar-i347](../people/laurencia-perez-escobar-i347.md) frontmatter), not Francisco’s.

## Marriage hypothesis (contributor, secondary)

On **GWB4-RBJ** (Soraida), a Tree **custom fact** (URL-encoded in GedcomX) reads:

> se necesita Fuente de matrimonio para confirmar posible **mat. 1908 Parral, libro 1, ins. 138** y ahí confirmar los hijos.

| Field | Tree assertion |
|-------|----------------|
| Year | **1908** (not 1910–1912 band used in Dec civil scouts) |
| Circunscripción | **Parral** |
| Libro | **1** |
| Inscripción | **138** |

Indexed marriage search **1630787**, **1908**, Parral, marriage facet → **(0)** personas (same session, Dec 2026).

## Other Tree vitals (secondary)

| Person | Fact | Value |
|--------|------|-------|
| GW1Q-H7J | Birth | **1882** |
| GW1Q-H7J | Birth registration place (custom) | **San Javier, Linares, Maule** |
| GWB4-RBJ | Birth / christening | **25 Nov 1885** / **25 Apr 1886**, Linares |

## Tree sources API (27 Dec 2026)

| Person | `GET …/persons/{id}/sources` |
|--------|------------------------------|
| **GWB4-RBJ** | **0** sources — marriage **1908 / 138** only in **custom fact** text |
| **GW1Q-H7J** | **0** sources (same session) |

No attached **1630787** persona or film citation on Tree for this marriage.

## Parral index sweep (done 27 Dec 2026)

DGS **4702604** — **dual-index** read — [transcription](../sources/corpus/parral-matrimonio-index-dgs-map-2026/transcription-tree-lead-1908.md):

| Index | Frames | **1908 / Libro 1 / Inscrip. 138** | **Pérez × Escobar** |
|-------|--------|-----------------------------------|---------------------|
| Item **3** matrimonio *con* | **300–431** | **No** **1908** year band filmed (floor **~1918**) | **Not** on **P** floor [388](../sources/corpus/parral-matrimonio-index-dgs-map-2026/images/tree-lead-1908/frame-00388.jpg) |
| Items **1–2** vital single-name | **~23–298** (+ probes) | **E:** [23](../sources/corpus/parral-matrimonio-index-dgs-map-2026/images/tree-lead-1908/frame-00023.jpg) = **Espinoza Castro Lucrecia** · **P:** [74](../sources/corpus/parral-matrimonio-index-dgs-map-2026/images/tree-lead-1908/frame-00074.jpg) = **Pino Sepúlveda Carlos** | **Not** seen; **138** is unrelated vital homonyms |

## Follow-on searches (agent)

1. ~~**Catalog 96022** full `films` list~~ — **27 Dec 2026:** all three inverted indexes share **4702604**; matrimonio actas end **1901–1902** — [parral-catalog-96022-films-2026](parral-catalog-96022-films-2026.md).
2. **4702604** items **4–5** — map vs item **3** if title boards imply extra matrimonio index sheets.
3. **San Javier** birth-registration clue for Francisco — separate identity thread (vs **1879** Parral baptism **6DZ1-RX9Z**).

## Corpora to update when primary found

- [francisco-perez-soraida-marriage-1910](../sources/wishlist/francisco-perez-soraida-marriage-1910.md)
- [fs-tree-perez-cerpa-chile](../sources/corpus/fs-tree-perez-cerpa-chile/reference.md)
- [parral-matrimonio-index-dgs-map-2026](../sources/corpus/parral-matrimonio-index-dgs-map-2026/reference.md)
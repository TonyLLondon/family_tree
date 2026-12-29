# Linares department — FS civil index gaps (Dec 2026)

Working memo for [Francisco Pérez × Soraida Escobar](../sources/wishlist/francisco-perez-soraida-marriage-1910.md) commune sweeps.

## Communes with **1910+** inverted index browsable at home

| Commune | Catalog | Index DGS | Matrimonio **E**/**P** audit | Actas on FS |
|---------|---------|-----------|------------------------------|-------------|
| Parral | 96022 | 4702604 | **P** block **1918+** only — [map](../sources/corpus/parral-matrimonio-index-dgs-map-2026/reference.md) | to **~1902** registers |
| Yerbas Buenas | 36669 | 4702605 | **329** / **359** — negative | to **1903** |
| San Javier | 26728 | 4701280 | **475** / **548** — negative | to **1903** |
| Nirivilo | 14481 | 4702564 | **271** / **306** — negative | to **1903** |
| Villa Alegre | 36252 | 4702606 | **270** / **303** — negative — [corpus](../sources/corpus/villa-alegre-fs-coverage-2026/reference.md) | to **1903** |
| Linares (city) | 96018 | — | no **1910+** index item | to **1903** |

## Catalog entries **without** online film items (`films` empty)

| Commune | Catalog | Title | Notes |
|---------|---------|-------|-------|
| **Longaví** | [225591](https://www.familysearch.org/search/catalog/225591) | *Registros civiles, 1910-1932* · `films` empty — [corpus](../sources/corpus/longavi-fs-coverage-2026/reference.md) | Metadata only; **no** DGS browse (27 Dec 2026) |
| **Colbún** | — | `catalog --author` / `--place` **Maule** → **0** hits (27 Dec 2026) | No FS civil or parish card in Linares **Registros** online list (16 hits) |
| **Retiro** | — | same | Only false hit: **Rinconada de Parral** [36229](https://www.familysearch.org/search/catalog/36229) on `--place "Retiro, Linares"` |

## Registers only to **1903** (no index band for **1910–1912**)

| Commune | Catalog | `films` sample |
|---------|---------|----------------|
| **Huerta del Maule** | [36356](https://www.familysearch.org/search/catalog/36356) | Civil to **1903** — [corpus](../sources/corpus/huerta-del-maule-fs-coverage-2026/reference.md); parish [52158](https://www.familysearch.org/search/catalog/52158) matrimonios **1890–1914** item **8** not swept |

## Parish matrimonios **1910+** (image access)

| Parish | Catalog | Item | DGS | Home `fetch` | Matrimonio years |
|--------|---------|------|-----|--------------|------------------|
| Villa Alegre | [52291](https://www.familysearch.org/search/catalog/52291) | **3** | **7846517** | **FSC-gated** at home (CLI **403**; ARK **Image Restricted**) — [corpus](../sources/corpus/villa-alegre-parish-fs-coverage-2026/reference.md) | **1900–1935** |
| Huerta del Maule | [52158](https://www.familysearch.org/search/catalog/52158) | **8** | **7848227** | **FSC-gated** at home — [corpus](../sources/corpus/huerta-parish-fs-coverage-2026/reference.md) | **1890–1914** |
| Linares (city) San Ambrosio | [17546](https://www.familysearch.org/search/catalog/17546) | **24** | (item list only) | centre-gated browse | **1894–1903** — [corpus](../sources/corpus/linares-parish-fs-coverage-2026/reference.md) |

## Next agent work

1. Re-run `films 225591` if Longaví items appear on FS.
2. Parish-register catalogs for **Colbún** / **Retiro** if civil author lines stay missing.
3. **Records** **1630787** via CLI: blocked by WAF on `personas` (27 Dec 2026) — see [synthesis](perez-escobar-marriage-fs-synthesis-2026.md) · [policy § blocking](../policies/familysearch-session-harvest.md#fs-blocking-matrix-agents).
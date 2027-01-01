# Francisco Pérez × Soraida Escobar — FamilySearch sweep synthesis (Dec 2026)

> **Filter error, noted 31 December 2026.** The searches here that used `f.recordType=3` or `--record-type marriage` did not search marriages. Tests of the search service show 0 = birth, 1 = marriage, 2 = death, 3 = census. A result of 0 from them does not count as a negative; they need repeating with code 1. A repeat was planned on 31 December 2026 but did not run, because FamilySearch was refusing requests (HTTP 429).

Working memo closing the **home FS** pass for civil marriage **~1910–1912**. Master tracker: [francisco-perez-soraida-marriage-1910](../sources/wishlist/francisco-perez-soraida-marriage-1910.md).

## Couple and anchor facts

| Person | Tree | Anchor |
|--------|------|--------|
| Francisco Antonio Pérez | [I350](../people/francisco-antonio-perez-i350.md) | **1879** Parral parish index; Laurencia **1912** Parral nac. index **Libro 1 / 532** |
| Soraida del Carmen Escobar Muñoz (Zoraida) | [I351](../people/zoraida-escobar-i351.md) | **1886-11-25** baptism Linares parish **6ZH2-ZBRV** |

Marriage year inferred **1910–1912** from Laurencia **1912** (before first child); **FamilySearch Tree** contributor on **GWB4-RBJ** also cites **1908** Parral **libro 1** inscrip. **138** (secondary, unproved) — [tree API lead](perez-escobar-fs-tree-api-lead-2026.md). Likely circumscriptions: **Parral**, **Linares** city, or adjacent Linares department communes.

## What home FS ruled out (civil inverted index)

Every Linares-department commune with a browsable **1895–1932** (or similar) **matrimonio** *contrayente* index on FamilySearch was read on the **E** (Escobar) and **P** (Pérez) tabs for **1910–1912**:

| Commune | Corpus |
|---------|--------|
| Parral | [parral-matrimonio-index-dgs-map-2026](../sources/corpus/parral-matrimonio-index-dgs-map-2026/reference.md) — **P** band starts **~1918** on item audited |
| Yerbas Buenas | [yerbas-buenas-fs-coverage-2026](../sources/corpus/yerbas-buenas-fs-coverage-2026/reference.md) |
| San Javier | [san-javier-fs-coverage-2026](../sources/corpus/san-javier-fs-coverage-2026/reference.md) |
| Nirivilo | [nirivilo-fs-coverage-2026](../sources/corpus/nirivilo-fs-coverage-2026/reference.md) |
| Villa Alegre | [villa-alegre-fs-coverage-2026](../sources/corpus/villa-alegre-fs-coverage-2026/reference.md) |

**Result:** No index line for **Francisco Antonio Pérez** × **Soraida / Zoraida Escobar** (or **Escobar Muñoz** bride) in those years on the spreads captured.

Digitized **matrimonio actas** on Parral catalog **96022** stop at **1901–1902** (**27 Dec 2026** `films` re-run — [parral-catalog-96022-films-2026](parral-catalog-96022-films-2026.md)); **1910+** evidence on FS is **index-only** where an inverted index exists—and Parral matrimonio *con* index on **4702604** does not film **1908** / **1910–17** bands.

## Communes without **1910+** civil index browse

| Case | Detail |
|------|--------|
| Linares (city) civil | [96018](../sources/corpus/linares-fs-register-coverage-2026/reference.md) — registers to **1903** |
| Huerta del Maule civil | [36356](../sources/corpus/huerta-del-maule-fs-coverage-2026/reference.md) — no combined index |
| Longaví | [225591](../sources/corpus/longavi-fs-coverage-2026/reference.md) — catalog card, **no DGS** items (`films` empty 27 Dec 2026) |
| Colbún / Retiro | No **Registros civiles** author on FS in Linares online list — [gaps](linares-dept-fs-marriage-index-gaps-2026.md) |

## Indexed collection **1630787** (Chile civil)

Queries with **Pérez** groom + spouse **Escobar**, marriage **1910–1911**, places **Parral** / **San Javier** / **Nirivilo** / **Linares** / **Maule** returned **no** matching **matrimonio** persona in usable runs (homonym births/deaths only where noted in wishlist).

**CLI** `fs_search.py records` → `hr/v2/personas` is **WAF-blocked** (stall or **403**) from the vault shell; **`films` / `fetch`** still work.

**Browser-fleet** (`familysearch` profile, signed in **27 Dec 2026**): marriage facet **`f.recordType=3`**, collection **1630787**, years **1909–1913** → **0** matrimonio personas for **Francisco** / **Soraida** / **Zoraida** **Pérez** × **Escobar** (Parral, Maule, and Chile-wide queries) — [corpus](../sources/corpus/francisco-perez-soraida-fs-indexed-search-2026/reference.md). Without the marriage facet, the same spouse filter returns unrelated **birth** hits only.

Together with the **civil inverted-index** reads, indexed FamilySearch does **not** show this civil marriage in **1630787** for **~1910–1912** (or **1908** Parral alone) under standard name bands.

## Tree API lead vs Parral DGS **4702604** (27 Dec 2026)

| Channel | Result |
|---------|--------|
| Tree **GWB4-RBJ** custom fact | Possible **mat. 1908** Parral **libro 1** inscrip. **138** — needs primary |
| Tree **`/sources`** on **GWB4-RBJ** / **GW1Q-H7J** | **0** attachments — no persona URL behind the note |
| Item **3** matrimonio *con* (**300–431**) | **No** **1908** band; **P** floor [388](../sources/corpus/parral-matrimonio-index-dgs-map-2026/images/tree-lead-1908/frame-00388.jpg); **no** Pérez × Escobar |
| Items **1–2** vital single-name (**~23–298**) | **1908 / libro 1 / 138** = **[Espinoza Castro Lucrecia](../sources/corpus/parral-matrimonio-index-dgs-map-2026/images/tree-lead-1908/frame-00023.jpg)** (E) and **[Pino Sepúlveda Carlos](../sources/corpus/parral-matrimonio-index-dgs-map-2026/images/tree-lead-1908/frame-00074.jpg)** (P) — **not** the couple; **no** marriage *con* format |

Full audit — [transcription](../sources/corpus/parral-matrimonio-index-dgs-map-2026/transcription-tree-lead-1908.md).

**Interpretation:** On FamilySearch’s Parral reel, the Tree **1908 / 138** tuple **does not** index **Pérez × Escobar**. Item **3** never filmed **1908** matrimonio index years; item **1–2** shows **138** as **other persons’** vital lines. The note may be **wrong type/year**, **off-reel**, or **another commune**—still not proof the marriage did not occur.

## Parish registers on FS

| Parish | Matrimonio coverage on FS | Home read |
|--------|---------------------------|-----------|
| Parral San José [34263](../sources/corpus/parral-parish-fs-coverage-2026/reference.md) | to **1904** | Centre-gated images |
| Linares San Ambrosio [17546](../sources/corpus/linares-parish-fs-coverage-2026/reference.md) | to **1903** | Centre-gated |
| Villa Alegre [52291](../sources/corpus/villa-alegre-parish-fs-coverage-2026/reference.md) | **1900–1935** item **3** | FSC **Image Restricted** at home (Dec 2026) |
| Huerta [52158](../sources/corpus/huerta-parish-fs-coverage-2026/reference.md) | **1890–1914** item **8** | FSC **Image Restricted** at home |

**~1910–1912** parish marriages in Villa Alegre or Huerta are **not** excluded by evidence — only **unread** at home (**Image Restricted** on ARK; FSC / affiliate capture required).

## Open gaps

1. **SRCEI / Archivo Regional Maule** — matrimonio **1910–1912** by names (plantilla on wishlist); no inscription number from FS index.
2. **Longaví** civil — re-run `films 225591` when DGS appears; commune not index-swept.
3. **Parish** item **3** / **8** above — family-history centre or affiliate browse, or future FS rights change.
4. **Indexed CLI** — only when WAF allows `fs_search.py records` (see [familysearch-session-harvest § blocking matrix](../policies/familysearch-session-harvest.md#fs-blocking-matrix-agents)).

## Interpretation (working)

The negative civil-index passes across **six** communes make a **Parral** or **Linares-area civil registration elsewhere** likely if FS indexing is complete — but **Colbún**, **Retiro**, **Longaví**, and **church** registers are not exhausted. Absence on FS is **not** proof the marriage did not occur.

## Related

- [chile-maule-civil-records-without-familysearch](chile-maule-civil-records-without-familysearch.md)
- [linares-dept-fs-marriage-index-gaps-2026](linares-dept-fs-marriage-index-gaps-2026.md)
# Francisco Cerpa × Ana Delia González Torres — marriage index 1909 (Chanco)

**Goal:** Locate primary **matrimonio inscripción 59 / libro 1 / año 1909** for [Francisco Cerpa](../../../people/francisco-cerpa-i348.md) and [Ana Delia González](../../../people/ana-gonzalez-i349.md). The index names both parties; the **register acta** (parents, ages, witnesses) is still missing on FamilySearch.

## Index (digitized)

**Film:** DGS **004702560** — *Índice de nacimientos, matrimonios, defunciones 1885–1932* (catalog **14290**).  
**Browse waypoint:** `MLKB-PTL:125170701,125827302,125262001` (709 images in this image group — **not** 1:1 with DGS page numbers).

| View | DGS page | Browse `pos` | Image ARK | Facsimile |
|------|----------|--------------|-----------|-----------|
| Groom (**C** matrimonios) | 365 | **361** | `3:1:939K-PS95-8X` | [index-matrimonios-C-1909-pos361.jpg](images/index-matrimonios-C-1909-pos361.jpg) |
| Bride (**G** matrimonios) | 384 | **380** | `3:1:939K-PS9P-JV` | [index-matrimonios-G-pos380.jpg](images/index-matrimonios-G-pos380.jpg) |

**Rule of thumb (this group):** `browse_pos ≈ dgs_page − 4`. Using browse **pos 365** lands on the **D** matrimonios index, not Cerpa — that mismatch caused earlier bad downloads.

**Indexed text (1909):**

| Line | Entry | Vol | Text |
|------|-------|-----|------|
| C section | 59 | 1 | **Cerpa, Francisco** con **González, Ana Delia** |
| G section | 59 | 1 | **González Torres, Ana Delia** con **Cerpa, Francisco** |

Bride indexed with maternal **Torres**; given name **Ana Delia** on both lines (not “Rosalía” on the G spread).

**CLI fetch (3000px):**

```bash
.venv/bin/python scripts/fs_search.py browse 'MLKB-PTL:125170701,125827302,125262001' \
  --catalog 14290 --collection 1630787 --pos 361 --width 3000 -o groom-index.jpg
.venv/bin/python scripts/fs_search.py browse 'MLKB-PTL:125170701,125827302,125262001' \
  --catalog 14290 --collection 1630787 --pos 380 --width 3000 -o bride-index.jpg
```

Deepzoom by DGS page (matches local `page-0365.jpg` / `page-0384.jpg` in `media/docs/chile-chanco/`):

`dgs:004702560.004702560_00365` · `dgs:004702560.004702560_00384`

## Register acta (not on FamilySearch)

Catalog **14290** film list (browser, Nov 2026) includes **Matrimonios 1901** (DGS **4702844**) and earlier volumes — **no “Matrimonios 1909”** row. Indexed civil search (`records --marriage-year 1909`, Chanco, Cerpa × González) returns **no marriage persona**.

**Next:** order inscripción **59/1909** from Registro Civil / SRCEI, or hold until a 1909 matrimonios film appears on catalog 14290. See [chile-maule-civil-records-without-familysearch](../../../research/chile-maule-civil-records-without-familysearch.md).

## Related

- [chanco-index-cerpa-gonzalez-marriages-1900-1909](../chanco-index-cerpa-gonzalez-marriages-1900-1909/reference.md)
- [chile-santiago-cerpa-chanco-2026](../chile-santiago-cerpa-chanco-2026/reference.md) (Santiago × Garrido 1900 — plausible paternal branch)

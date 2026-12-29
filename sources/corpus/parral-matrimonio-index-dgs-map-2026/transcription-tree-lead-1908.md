# Parral DGS **004702604** — Tree lead **1908 / libro 1 / inscrip. 138** (Dec 2026)

**Film:** 1219420 · **DGS:** **004702604** · **Catalog:** [96022](https://www.familysearch.org/search/catalog/96022) · **Method:** `fs_search.py fetch` + image read · **Trigger:** contributor custom fact on Tree **GWB4-RBJ** — [research memo](../../../research/perez-escobar-fs-tree-api-lead-2026.md).

**Target couple:** **Francisco Antonio Pérez** × **Soraida del Carmen Escobar Muñoz** (also **Zoraida**).

**Corpus images:** [images/tree-lead-1908/](images/tree-lead-1908/) (**260+** frames: item **3** sweep **300–431**, item **1–2** band **23–298** and high **830–855**).

## Question

On FamilySearch’s digitized Parral reel, does **1908 / Libro 1 / Inscripción 138** index a **matrimonio** for this couple—or anything that confirms the Tree note?

## Reel architecture (two inverted indexes)

| Item | DGS frames (approx.) | Format | Years on film |
|------|----------------------|--------|---------------|
| **1–2** | **1–299** (non-sequential by letter) | **Single-name** vital index — *Apellidos y Nombres / Año / Libro / Inscripción / Página* | ~**1885–1918** (band varies by letter) |
| **3** | **300–431** | **Matrimonio** *con* index — groom × bride + inscrip. | **~1918–1932** per letter (newest → floor) |
| **4+** | **431+** | Civil **register** volumes (actas), not index | actas to ~**1901–1902** on FS |

The Tree citation uses the same **libro / inscripción** tokens as **both** index types. A contributor may have copied civil numbers from a **vital** line, a **matrimonio** line, or an off-film register.

---

## Item **3** — matrimonio *con* index (frames **300–431**)

| Frame | Tab | Years on spread | Note |
|-------|-----|-----------------|------|
| [302](images/tree-lead-1908/frame-00302.jpg) | — | — | Item **3** title board |
| [310](images/tree-lead-1908/frame-00310.jpg) | **A** / **B** | 1920–1921; 1930–1932 | Newest end of alphabet run |
| [324](images/tree-lead-1908/frame-00324.jpg) | **C** | **1918** Libro 2 | Inscrip. **138** = *Castillo Fuentes* × *Garrido Méndez* (not Pérez) |
| [352](images/tree-lead-1908/frame-00352.jpg) | **G** | **1918–1919** | Inscrip. **138** = *Garrido Teudos* × *Castillo Fuentes* |
| [388](images/tree-lead-1908/frame-00388.jpg) | **P** | **1918–1920** | **P** tab floor; inscrip. **137** = *Pérez Saundes María* — **no** line **138** on visible page; **no** Escobar |
| [431](images/tree-lead-1908/frame-00431.jpg) | — | — | *MATRIMONIOS* closing marker (item 3) |

**Result:** **No** **Año 1908** header anywhere in **300–431**. **No** **Pérez × Escobar** (any spelling) on audited **P** / **E** / cross-read bands. Inscrip. **138** on this item is **1918** homonyms only—inscription numbers are **per year/libro**, not a global marriage ID.

---

## Items **1–2** — single-name vital index (1908 / libro 1 / inscrip. **138**)

Format is **one person per line** (nacimientos / defunciones band on this reel—not *con* pairs). Swept **E**/**Espinoza** and **P**/**Pérez**/**Pino** spreads in frames **~23–78** and **~73–285** (plus probes **830–855**).

### **E** band — what **138** actually indexes in **1908**

| Field | Index value |
|-------|-------------|
| DGS frame | **[00023](images/tree-lead-1908/frame-00023.jpg)** |
| Manuscript page | **35** |
| Header | **Año 1908** |
| Name | **Espinoza Castro, Lucrecia** |
| Libro | **1** |
| Inscripción | **138** |

**Not** *Escobar Muñoz, Soraida*; **not** a marriage line.

### **P** band — what **138** actually indexes in **1908**

| Field | Index value |
|-------|-------------|
| DGS frame | **[00074](images/tree-lead-1908/frame-00074.jpg)** |
| Manuscript page | **146** |
| Header | **Año 1908** |
| Name | **Pino Sepúlveda, Carlos** |
| Libro | **1** |
| Inscripción | **138** |

**Not** *Pérez … Francisco Antonio*; **not** a marriage line.

### Pérez × Escobar on item **1–2** (same sweep)

| Check | Outcome |
|-------|---------|
| **Francisco** **Pérez** × **Escobar** bride, any year | **Not** seen on audited **P**/**E** frames |
| **1908** **Libro 1** **138** = couple | **Disproved** on film — slot is **Espinoza** (E) and **Pino** (P) vital homonyms |
| OCR on cursive headers | Unreliable; conclusions from **image read** |

---

## Tree API (27 Dec 2026)

`GET …/persons/GWB4-RBJ/sources` and **GW1Q-H7J** → **0** attached Tree sources; marriage **1908 / 138** lives in a **custom fact** on Soraida’s profile only (see [fs-tree-perez-cerpa-chile](../fs-tree-perez-cerpa-chile/reference.md)).

## Working conclusion

1. **Item 3 (matrimonio *con*):** the filmed index **does not include 1908**; floor **~1918** per letter—so the Tree date cannot be verified here.
2. **Items 1–2 (single-name):** **1908 / Libro 1 / 138** is occupied on the reel by **unrelated vital entries** (**Espinoza Castro Lucrecia**, **Pino Sepúlveda Carlos**), not **Pérez × Escobar**.
3. The contributor note remains **secondary** and **unproved** on FamilySearch pixels. Plausible readings: **mis-typed year**, **wrong index type** (vital vs matrimonio), **off-reel** register, or **another commune**. Indexed civil **1630787** (**1908**, Parral, marriage facet) and earlier **~1910–1912** inverted-index scouts stay **negative** for this couple.

**Agent follow-on:** catalog **96022** / SRCEI queue for **1908** matrimonio **acta** by names; do **not** attach **1918** inscrip. **138** homonyms on item **3** or the **1908** vital homonyms above to I350/I351.
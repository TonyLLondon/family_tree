# Helia Cerpa Pérez — ascending tree, confidence (Nov 2026)

Working chart from [Helia del Carmen Cerpa Pérez](../people/helia-cerpa-perez.md) (`I19`) upward. **Generation 1 parent names are treated as fixed** (family certainty). Everything above that is evidence-weighted from [`family-tree.json`](../family-tree.json) and Maule corpora.

**Hub:** [Evans × Cerpa-Pérez — Chile](../topics/evans-cerpa-perez-london-chile.md) · **Tracker:** [ancestor-tracker.md](../ancestor-tracker.md) (Chile slots 56–63) · **Field memo:** [chile-maule-civil-records-without-familysearch.md](chile-maule-civil-records-without-familysearch.md)

---

## How to read the percentages

| Band | Meaning |
|------|--------|
| **95–100%** | Family certainty and/or multiple primary records on **this person and this link** |
| **80–94%** | Primary civil index or acta for **this specific parent–child or marriage link** |
| **60–79%** | Strong register + sibling cluster / FS household; one hop still uncited |
| **40–59%** | Working tree hypothesis with partial primary support |
| **20–39%** | Mostly collaborative tree or line-extension research |
| **&lt;20%** | Colonial-depth placeholders |

Percentages are **per link** (parent → child), not “probability this entire branch is wrong.”

---

## Why generation 4 can look *more* certain than generation 3

This is not a mistake — it reflects **what each record actually proves**.

| Layer | What we often have | Typical strength |
|-------|-------------------|------------------|
| **Gen 2 → Helia’s grandparents** | Chanco **1909 marriage index**; **1912** birth index for Miguel | **High (~88%)** for Francisco × Ana Delia as Miguel’s parents |
| **Gen 3 → those grandparents’ parents** | **Hypothesis** (e.g. Francisco ← Juan de Dios × Rosa Mercedes because Santiago’s **1900** acta names that pair); Ana Delia ← Juan González × María Ynes from FS + Juan’s death record **without** Ana’s birth/marriage acta | **Moderate (~45–55%)** on the **child link** |
| **Gen 4 → great-grandparents of Juan, Valentin, Felipe** | **Death registrations** that name the **deceased’s** parents (Juan’s 1898 acta → Pablo × Prudencia; Valentin’s 1892 → Ignacio × Isabel; Felipe’s 1895 → Teodoro × Rosa) | **High (~80–85%)** that **those named people are the parents of Juan / Valentin / Felipe** |

So: **better vitals on the 1890s–1898 dead** can yield **stronger gen-4 names** than **weaker proof that gen-3 people are the exact parents of Francisco, Ana Delia, or Laurencia’s Francisco**. Confidence is **not monotonic by generation**; it tracks **record type per hop**.

**Cerpa line exception:** gen 4 above Francisco is **empty in the working tree** (do not use Talca **Fabián** for Chanco groom). Gen-3 **F267** is hypothesis-only until **1909 matrimonio acta 59**.

---

## Ascending tree (diagram)

```mermaid
flowchart BT
  H["Helia Cerpa Pérez b.1943 Parral<br/>100%"]
  M["Miguel Luis Cerpa González<br/>1912 Chanco d.1966<br/>100% names"]
  L["Laurencia del Carmen Pérez Escobar<br/>b.1912 Parral d.2002 Coquimbo<br/>100% names"]
  FC["Francisco Cerpa<br/>m.1909 Chanco #59"]
  AG["Ana Delia González Torres"]
  FP["Francisco Antonio Pérez Avejares<br/>b.~1882"]
  ZE["Soraida/Zoraida Escobar Muñoz<br/>b.~1885"]
  JD["Juan de Dios Cerpa"]
  RM["Rosa/María Mercedes Cancino"]
  JG["Juan González Cardenas<br/>1838–1898"]
  MY["María Ynes Parra"]
  VP["Valentín Pérez<br/>d.1892 Quirihue"]
  RG["Rosario González"]
  FE["Felipe Escobar<br/>1810–1895"]
  RU["Rosario Urrutia"]

  H --> M
  H --> L
  M --> FC
  M --> AG
  L --> FP
  L --> ZE
  FC --> JD
  FC --> RM
  AG --> JG
  AG --> MY
  FP --> VP
  FP --> RG
  ZE --> FE
  ZE --> RU
```

---

## Generation by generation

### Gen 0 — Helia

| Person | Confidence | Basis |
|--------|------------|--------|
| **Helia del Carmen Cerpa Pérez** | **100%** | [Person page](../people/helia-cerpa-perez.md); Estadio list; prohibition list; exile trail |

### Gen 1 — Parents (names fixed)

| Person | Confidence | Basis |
|--------|------------|--------|
| **Miguel Luis Cerpa González** (*Manuel Antonio* in index) | **100%** identity | Family; Chanco **1912** index **65** — [I346](../people/miguel-cerpa-gonzalez-i346.md) |
| **Laurencia del Carmen Pérez Escobar** | **100%** identity | Family; **16 Jul 1912** Parral, d. **2002** Coquimbo — [I347](../people/laurencia-perez-escobar-i347.md) |
| **Union → Helia (+ sibling Miguel Antonio)** | **~95%** | **F162**; two documented children |

### Gen 2 — Grandparents

| Person | Role | Confidence | Basis |
|--------|------|------------|--------|
| **Francisco Cerpa** | Miguel’s father | **~88%** | [1909 index 59](../sources/corpus/chile-francisco-cerpa-marriage-1909/reference.md); **1912** Cerpa González index — [I348](../people/francisco-cerpa-i348.md) |
| **Ana Delia González** (*González Torres* on bride line) | Miguel’s mother | **~88%** | Same index + **1912** maternal surname — [I349](../people/ana-gonzalez-i349.md) |
| **Francisco Antonio Pérez** (*Avejares* on FS) | Laurencia’s father | **~78%** | FS **GJ1B-GS3** sibling cluster; Parral **1912** index **Libro 1 / inscrip. 532** — [parral-index-nacimientos-1910-1925](../sources/corpus/parral-index-nacimientos-1910-1925/reference.md); full acta not on FS browse — [I350](../people/francisco-antonio-perez-i350.md) |
| **Zoraida / Soraida Escobar Muñoz** | Laurencia’s mother | **~75%** | Same household + **Pérez Escobar** index surname on Laurencia line — [I351](../people/zoraida-escobar-i351.md) |

### Gen 3 — Great-grandparents

| Line | Father | Mother | → Gen 2 child | Confidence |
|------|--------|--------|---------------|------------|
| **Cerpa** | Juan de Dios Cerpa | Rosa Mercedes Cancino | Francisco (**F267**) | **~50%** | [1900 acta](../sources/corpus/chile-santiago-cerpa-chanco-2026/reference.md) proves pair for **Santiago**; Francisco as brother unproven until **1909 register** |
| **González** | Juan González Cardenas | María Ynes Parra | Ana Delia (**F251**) | **~55%** child link; **~85%** Juan’s spouse on death acta | [Q241-2CJ8](../people/juan-gonzalez-cardenas-1838.md) |
| **Pérez** | Valentín Pérez | Rosario González | Francisco Pérez (**F252**) | **~45%** child link; **~90%** Valentin’s own filiation | [Valentin death](../sources/corpus/valentin-perez-death-1892/reference.md) vs [1879 baptism](../sources/corpus/1879-baptism-francisco-antonio-perez-parral/reference.md) (**Manuel Jesús** father) |
| **Escobar** | Felipe Escobar | Rosario Urrutia | Zoraida (**F253**) | **~75%** | Felipe **1895** death acta — [I708](../people/felipe-escobar-1810.md) |

### Gen 4 — 2×great-grandparents (selected)

| Line | Best guess | Confidence | Notes |
|------|------------|------------|--------|
| **Cerpa** | — | — | No Juan de Dios parents in tree; **Fabián/Talca** line is **collateral** only |
| **González** | Pablo González × Prudencia Arancibia | **~80%** | On **Juan’s** 1898 death acta (parents of Juan, not direct proof of Ana Delia) |
| **Pérez** | Ignacio Pérez × Isabel Mora | **~85%** | On Valentin’s 1892 death acta |
| **Escobar** | Teodoro Escobar × Rosa Segura | **~80%** | On Felipe’s 1895 death acta |

### Gen 5+ — Deepest lines (summary)

| Line | Deepest in tree | Confidence |
|------|-----------------|------------|
| **González** | Pedro González → José González (~1780s) | **~25–35%** |
| **Pérez** | Simón Pérez → Juan Pérez (~1690s) | **~30–40%** mid-chain; **&lt;25%** for ~1690s |
| **Escobar** | Pablo Escobar (~1720) | **~25–35%** |

---

## FamilySearch caveats (Nov 2026)

- Indexed persona **Q24R-TZ42** (Abraham, Francisco × Bersabé) **does not match** image ARK `3:1:939K-PJ9N-58` (different Abraham, **1898**, Dionisio × Villagrán). See [chanco-cerpa-birth-actas-2026](../sources/corpus/chanco-cerpa-birth-actas-2026/reference.md).
- **`fs_search.py browse --pos`** uses **1-based** FS offset (fixed Nov 2026); **`films 14290`** works via catalog item API.

---

## What would move confidence most

| Priority | Target | Effect |
|----------|--------|--------|
| **P1** | Chanco **matrimonio 59/1909** (full acta) | **F267** + **F251** bride/groom parent names → gen 3 **~50–55% → ~85%+** on Cerpa and González |
| **P2** | Parral **Laurencia 1912** (+ marriage Francisco × Zoraida) | Index **532/1912** done; **full acta** + matrimonio index → gen 2 **~78% → ~88%**; tests **F252** vs **1879 baptism** |
| **P3** | Chanco **1912** nacimientos **65/82** (when digitized or SRCEI) | Confirms Miguel/Juana filiation independent of index |
| **P4** | Continue **ML28-GPD** / libro **2** register browse for groom Francisco birth | May find unindexed Francisco or force rethink of **F267** |

SRCEI orders for P1–P2 are documented on [wishlist](../sources/wishlist/chanco-srcei-certificate-orders.md) (household policy: not pursued unless that changes).

---

## One-line summary

**Helia’s parents (100%)** and **Miguel’s parents Francisco × Ana Delia (~88%)** are the strongest rungs; **great-grandparent *names*** on González/Pérez/Escobar can look stronger on **death actas** than **gen-3 *links* to Francisco, Ana Delia, and Laurencia’s Francisco**, because the records prove different hops.

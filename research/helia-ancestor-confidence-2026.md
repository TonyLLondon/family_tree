# Helia Cerpa Pérez: how sure each step of the tree is

First written November 2026. Rewritten 31 December 2026 after the records were read again. Working chart upward from [Helia del Carmen Cerpa Pérez](../people/helia-cerpa-perez.md) (`I19`). Her parents' names are treated as fixed, on the family's word.

**Hub:** [Evans × Cerpa-Pérez, Chile](../topics/evans-cerpa-perez-london-chile.md) · **Tracker:** [ancestor-tracker.md](../ancestor-tracker.md) (Chile slots 56–63) · **Field memo:** [Maule civil records without FamilySearch](chile-maule-civil-records-without-familysearch.md) · **Earlier version, with percentages:** [earlier wording](chile-source-notes-earlier-text.md#helia-ancestor-confidence-2026)

## In short

Helia's parents and grandparents stand. Above them only one pair of great-grandparents rests on a record: Sofanor Escobar and Lorenza Muñoz. The other three pairs are unsupported.

The first version gave each link a percentage. The figures were impressions, and several were too high. This version says what each link rests on.

| Word | Meaning |
|---|---|
| **Proved** | A record read from its image names the parents of that person |
| **Supported** | A church or civil index names them, and the image has not been read |
| **Family** | The family's own knowledge |
| **Probable** | Fits the records, but another reading is possible |
| **Unsupported** | No record says so |
| **Contradicted** | A record says otherwise |

## A good record one step up does not mend a gap below

Death registers often name the parents of the person who died. So the parents of Juan González and Valentín Pérez are proved. That says nothing about whether Juan and Valentín were Helia's great-grandparents. The first version let the strong records lend weight to the weak links beneath them.

## The tree

```mermaid
flowchart BT
  H["Helia Cerpa Pérez<br/>b. 1943 Parral"]
  M["Miguel Luis Cerpa González<br/>d. 1966"]
  L["Laurencia Pérez Escobar<br/>1912–2002"]
  FC["Francisco Cerpa<br/>m. 1909 Chanco"]
  AG["Ana Delia González Torres"]
  FP["Francisco Antonio Pérez Avejares<br/>b. ~1882"]
  ZE["Soraida Escobar Muñoz<br/>b. 1885"]
  SE["Sofanor Escobar"]
  LM["Lorenza Muñoz"]
  JD["Juan de Dios Cerpa ×<br/>Rosa Mercedes Cancino"]
  JG["Juan González Cárdenas ×<br/>María Ynes Parra"]
  VP["Valentín Pérez ×<br/>Rosario González"]
  H --> M
  H --> L
  M --> FC
  M --> AG
  L --> FP
  L --> ZE
  ZE --> SE
  ZE --> LM
  FC -. unsupported .-> JD
  AG -. unsupported .-> JG
  FP -. unsupported .-> VP
```

## Link by link

### Helia, her parents and grandparents

| Child | Parents | Rests on |
|---|---|---|
| Helia, b. 1943 | [Miguel Luis Cerpa González](../people/miguel-cerpa-gonzalez-i346.md) × [Laurencia Pérez Escobar](../people/laurencia-perez-escobar-i347.md) (F162) | **Family**, with her two surnames. One brother, Miguel Antonio |
| Miguel | [Francisco Cerpa](../people/francisco-cerpa-i348.md) × [Ana Delia González](../people/ana-gonzalez-i349.md) | **Family**. The couple's marriage is in the [Chanco index, 1909, entry 59](../sources/corpus/chile-francisco-cerpa-marriage-1909/reference.md) |
| Laurencia | [Francisco Antonio Pérez](../people/francisco-antonio-perez-i350.md) × [Soraida Escobar Muñoz](../people/zoraida-escobar-i351.md) | Shared online tree (GJ1B-GS3), with her surnames in the [Parral index, 1912, entry 532](../sources/corpus/parral-index-nacimientos-1910-1925/reference.md). The full entry has not been seen |

**Miguel's birth.** That he is *Manuel Antonio*, entry 65 in the Chanco birth index for 1912, is **probable** only. The family gave 1910. José M. Cerpa Flores and María T. González married at Chanco in 1910 (entry 31), so the 1912 child could be theirs.

**Laurencia's birthday**, 16 July 1912, comes from the shared online tree. She died at Coquimbo in 2002.

### Great-grandparents

| Child | Parents given | Verdict | Rests on |
|---|---|---|---|
| Soraida Escobar | [Sofanor Escobar](../people/sofanor-escobar-linares.md) × [Lorenza Muñoz](../people/lorenza-munoz-i749.md) | **Supported** | [Baptism index, Linares, 1886](../sources/corpus/soraida-escobar-baptism-1886-linares/reference.md) |
| Francisco Cerpa | Juan de Dios Cerpa × Rosa Mercedes Cancino (F267) | **Unsupported** | The [1900 marriage](../sources/corpus/chile-santiago-cerpa-chanco-2026/reference.md) names them as Santiago's parents only |
| Ana Delia González | Juan González Cárdenas × María Ynes Parra (F251) | **Unsupported** | The 1909 index calls her González **Torres**, which counts against it |
| Francisco Pérez | Valentín Pérez × Rosario González (F252) | **Unsupported** | Other leads: the surname Avejares, and an [1879 baptism](../sources/corpus/1879-baptism-francisco-antonio-perez-parral/reference.md) with a father Manuel Jesús |

**Felipe Escobar** (about 1810–1895) is no longer Soraida's father. The first version had him with Rosario Urrutia, at about 75%. She was in fact his mother, and his wife was Rosa Rivera. The Escobar line above him, Teodoro and then Pablo, goes with him.

### Further back, on lines not proved to be Helia's

| Child | Parents given | Verdict | Rests on |
|---|---|---|---|
| Juan González Cárdenas | Pablo González × Pabla Cárdenas | **Proved** | [Death register, 1898](../sources/corpus/juan-gonzalez-cardenas-death-1898/reference.md). The first version wrongly had Prudencia Arancibia here |
| Pablo González of Illapel | Pedro González × Prudencia Arancibia | **Supported** | [Burial index, 1878](../sources/corpus/pablo-gonzalez-burial-1878/reference.md). Nothing shows that he was Juan's father |
| Pedro González of La Serena | José González × Juana Lorca | **Supported** | [Burial index, 1842](../sources/corpus/chile-gonzalez-lineage-extension-2026/reference.md). He was about 16 when Pablo was born, so probably not Pablo's father |
| Valentín Pérez | Ignacio Pérez × Isabel Mora | **Proved** | [Death register, 1892](../sources/corpus/valentin-perez-death-1892/reference.md) |
| Ignacio Pérez | Simón Pérez × Pascuala Villanueva | **Supported** | Two agreeing church indexes, [1818](../sources/corpus/fs-6rq6-zsqw-ignacio-isabel-marriage-1818/reference.md) and [1856](../sources/corpus/chile-perez-line-extension-2026/reference.md) |
| Simón Pérez | Juan Pérez × Catalina Vásquez (removed from the tree, 31 December 2026; Martín added) | **Contradicted** | His [burial index, 1845](../sources/corpus/chile-perez-line-extension-2026/reference.md) names **Martín Pérez**. No record of Catalina exists |

**Cerpa:** no parents are given for Juan de Dios. The Talca family of Fabián Cerpa has no known connection with Helia.

## FamilySearch cautions

- The indexed entry **Q24R-TZ42** (Abraham, son of Francisco × Bersabé) **does not match** image `3:1:939K-PJ9N-58`, which shows a different Abraham, of **1898**, son of Dionisio and a Villagrán. See [the Chanco birth entries](../sources/corpus/chanco-cerpa-birth-actas-2026/reference.md).
- **`fs_search.py browse --pos`** counts from 1 (fixed November 2026). **`films 14290`** works through the catalogue item.

## What would settle most

| Priority | Record | What it would show |
|---|---|---|
| **P1** | Chanco marriage, **1909, entry 59** (full entry) | The parents of both Francisco Cerpa and Ana Delia |
| **P2** | Marriage of Francisco Pérez and Soraida Escobar, and Laurencia's full birth entry (**1912, entry 532**) | Francisco Pérez's parents, and whether he is the child of 1879 |
| **P3** | Chanco births, **1912, entries 65 and 82** | Whether Miguel and Juana de Dios were children of Francisco and Ana Delia, or of the couple married in 1910 |
| **P4** | Register browse for Francisco Cerpa's birth (film **ML28-GPD**, book **2**) | An unindexed Francisco |

Ordering certificates from the Chilean civil registry for P1 and P2 is described in the [wishlist](../sources/wishlist/chanco-srcei-certificate-orders.md). The household does not pursue it unless that changes.

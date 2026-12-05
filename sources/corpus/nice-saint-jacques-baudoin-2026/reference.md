# Saint-Jacques (Nice) — Baudoin cluster (FamilySearch pass, Nov 2026)

**Goal:** Locate **Giuseppa Baudoin (I139)** baptism and parallel **Baudoin** line outside **S. Bartolomeo** (173771).

**Catalog:** [287685](https://www.familysearch.org/search/catalog/287685) · **DGS:** **9101622** (baptêmes **1825–1855**), **9101621** (mariages **1814–1837**), **9101654** (baptêmes **1838–1841**, Italian forms **San Giacomo Apostolo**).

La Trinité / **Trinità Vittorio** domicile on Julien 1853 godmother act → **Saint-Jacques** parish books are the nearest online match to that commune network.

## Index vs register (9101622)

Alphabetic **tables** sit at film **~00485–00520** (book pp. **250+**). The right-hand number is a **yearly act / folio key**, **not** always identical to the printed register page (e.g. **1829 JB → 333** matches reg. **333** at fetch **00175**; **1833 André → 598** matches reg. **591–592** at fetch **00310**). Use index to find **year + name**, then browse register by **date** or approximate page.

## Baudoin — index rows (tables)

| Year | Index | Child | de (father) | Key |
|------|-------|-------|-------------|-----|
| **1828** | [491](images/sj1622-idx-00491.jpg) | Thérèse Pascaline | Louis | **215** |
| **1828** | 491 | Césarise Amélie | Joseph | **219** |
| **1829** | 491 | Fortuné Célestin | Joseph | **317** |
| **1829** | 491 | **Jean-Baptiste** | **Jean-Baptiste** | **333** |
| **1831** | [492](images/sj1622-idx-00492.jpg) | François | Jean-Bapt. | **431** |
| **1832** | [493](images/sj1622-idx-00493.jpg) | Thérèse Séraphine | Jean | **540** |
| **1833** | [494](images/sj1622-idx-00494.jpg) | André | Jean-Bapt. | **598** |
| **1833** | 494 | Justinien / Blaise | Joseph / Jean | **629** |
| **1835** | [495](images/sj1622-idx-00495.jpg) | July | Jean-Bapt. | **685** |
| **1835** | 495 | Barthelemy | Jean-Bapt. | **728** |

## Register acts captured

### **Joanne Baptista Baudoin** × **Theresia Carles**

| Birth | Register | Image | Notes |
|-------|----------|-------|--------|
| **22 Oct 1829** JB | **333** | [00175](images/sj1622-baudoin-jb-1829-00175.jpg) | Godparents **JB** + **Anna Maria Carles** |
| **7 Oct 1832** Thérèse Séraphine | **540** | [00281](images/sj1622-act540-00281.jpg) | Godp. **Petrus Arnulfo** × **Seraphina Letet**; collateral **Olivier** × **Rosa Bottin** |
| **20 Feb 1835** Bartholomeus | **728** | [00377](images/sj1622-reg728-00377.jpg) | Index “July” = **Julius** homonym on **685** (below) |

### **Joanne Baptista Baudoin** × **Francisca Arisson / Ardoin**

| Birth | Register | Image | Notes |
|-------|----------|-------|--------|
| **13 Jun 1833** André | **591** | [00310](images/sj1622-reg598-00310.jpg) | Mother **Francisca Arisson** |
| **6 Sep 1834** Julius | **685** | [00355](images/sj1622-reg685-00355.jpg) | Godp. **Julius Baudoin** × **Maria Durante** |

*(Same given name **Joannes Baptista** in Latin — **two unions** or **Arisson → Ardoin** spelling; reconcile with marriage film **9101621**.)*

### Other **Baudoin** lines (same parish)

| Date | Act | Parents / role | Image |
|------|-----|----------------|--------|
| **Jan 1828** | **216** | **Aloisio Baudoin** × **Constantia Giraudi** → **Theresia Pascalina** | [00116](images/sj1622-hunt-00116.jpg) |
| **Jan 1828** | **217** | **Joanne Francisco Baudoin** × **Aloisia Magdalena Brestoloso** → **Josephina Lucretia** | [00116](images/sj1622-hunt-00116.jpg) |
| **Aug 1831** | **459** | **Joseph Maria Baudoin** (*advocatus*) × **Margarita Daideri** → **Francisca Josephina Baptistina** | [00238](images/sj1622-francois-00238.jpg) |
| **Aug 1831** | **459** | **Clementia Baudoin** × **Carolo Bermond** → **Joannes Baptista** (godm. **Xaveria Baudoin**) | [00238](images/sj1622-francois-00238.jpg) |
| **Nov 1839** | **239** | **Benedetto Baudo** × **Luigia Baudoin** → **Francesca Giuseppina** (**9101654**) | [00150](images/sj1654-bapt-00150.jpg) |

**9101654** volume = Italian printed **Atti di nascita e battesimo**, **San Giacomo Apostolo**, **Nizza** ([00020](images/sj1654-bapt-00020.jpg) sample).

### Collateral **Bottin**

- **Aug 1837** — **Maria Francisca Antonia Bottin**; **Michaelis Bottin** × **Theresia Roglio** ([465](images/sj1622-bapt-00465.jpg))
- **Dec 1833** — godfather **Carolus Bottani** × **Maria Spagnol** ([328](images/sj1622-hunt-00328.jpg)) — likely **homonym**, not [Charles I138]( ../../../people/charles-bottin.md) (age **~4**)

## Giuseppa (I139)

**No** indexed **Giuseppa / Josepha / Josephine Baudoin** in **1828–1835 B** tables. Register pass shows **Josephina** / **Francisca Giuseppina** on **other** Baudoin fathers, not a clear match to **Giuseppa** on Julien’s **1853** act (**domicile S. Bartolomeo**). Still pursue: **S. Bartolomeo** Latin index leaves **1–2**; **9101654** full **1838–1841** index; **9101621** marriages (**Onorato × Belgrano**, **JB × Carles**).

## Marriages (9101621)

Sample **1835** register [00300](images/sj1621-mat-00300.jpg) — **no Baudoin** on folio. Index tail on this DGS **not** mapped; **Onorato × Belgrano** still open (also absent **9101673** S. Bartolomeo **1842–1843**).

## CLI

```bash
.venv/bin/python scripts/fs_search.py films 287685
.venv/bin/python scripts/fs_search.py fetch 'dgs:009101622.009101622_00175' -o sources/corpus/nice-saint-jacques-baudoin-2026/images/sj1622-baudoin-jb-1829-00175.jpg
```

## People

- [Josèphe Baudouin](../../../people/josephine-baudouin.md) · [Charles Bottin](../../../people/charles-bottin.md)

## Related

- [S. Bartolomeo Baudoin / Giuseppa search 2026](../nice-baudoin-giuseppa-search-2026/reference.md)

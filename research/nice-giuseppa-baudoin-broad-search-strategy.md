# Giuseppa / Josèphe Baudoin (I139) — broad search strategy (Nov 2026)

**Anchor:** Mother on [Julien 1853](../sources/corpus/nice-bottin-giuliano-baptism-1853/reference.md) as **Baudoin Giuseppa**, domiciled **S. Bartolomeo**, Nice. **No baptism** pinned; **9101554**, **9101622**, **9101620** bapt indexes negative for **Giuseppa / Josephine / Josepha Baudoin** in the Nice parish cluster.

**Question:** Was she **born outside France** (or outside Nice communes already browsed)?

## What the evidence already allows

| Signal | Implication |
|--------|-------------|
| Given name **Giuseppa** (Italian) on parish act | Family is **Italo-Nissard**; birth **may** be Nice, **Menton**, **La Roquette**, or **Liguria** — not necessarily “France” in the modern sense. |
| **Marguerite Baudoin**, bride **1829**, **natam Rocchetta prope Varum** | At least one **JB Baudoin** line is tied to **La Roquette** (outside central Nice SJ/SR index closure **1814–1824**). |
| **Menton `Joseph` × `Julia Rosset`** cluster (SR **1832–1833** marriages; SJ **1836** **Pierre×Molinari**) | **Baudoin** women (**Aloysia**, **Maria**) with father **Joseph**, mother **Julia Rosset**, place **Menton** — **candidate sibling set** for a **Giuseppa** born **≤1832** in **Menton** or baptised **Sainte-Réparate** / **Menton parish** (not yet fully browsed for baptisms). |
| **Onorato Baudoin** × **Belgrano** (**1843** nati) | Same surname generation at **S. Bart.**; marriage **not** on sampled SJ/S. Bart. films — may hold **sibling** or **origin** clues when found. |
| Tree `birth_place: France` on [people/josephine-baudouin.md](../people/josephine-baudouin.md) | **Placeholder only** — not from a primary act. |

**Working age window for Julien’s mother (1853):** baptism **~1818–1835** (if **Josepha Francisca 1822** were she, age **~31** at Julien — chronologically possible but **parents Aloysio × Icart** unverified and not linked).

## FamilySearch **indexed** records (`fs_search.py records`) — Nov 2026 trial

Broad queries (**Giuseppa / Josephine / Josepha Baudoin**, birth **±25y**, **Italy**, **Alpes-Maritimes**, **Ventimiglia**, spouse **Bottin**) return **no usable Nice parish row**. Typical noise:

- Modern **INSEE** death index (Alpes-Maritimes)
- **Landau (Germany)** **Baudoin** christenings (homonym surname)
- Unrelated **Giuseppa** + other surnames in Italy civil collections

**Useful exception (collateral, not I139):** **Imperia / Ventimiglia** civil later records name **Chiara Filomena Filippa Baudoin**, **Maddalena Baudoin** (Pigna), etc. — proves **Baudoin** families on the **Italian side of the border**; **Giuseppa** could belong to that network and **migrate to Nice** before **1853**.

**Conclusion:** For I139, **indexed FS search is not a substitute** for **parish/civil browse** in the geography below.

## Priority geography (wider than “Nice 06”)

### A. Still **County of Nice** but not central Nice indexes

| Zone | Why | FS / other |
|------|-----|------------|
| **La Roquette** (Rocchetta) | **Marguerite** (**1829** bride), **Clementia** (**1827** SR) | Parish registers **not** fully mapped on FS; **AD06** civil may name birthplace |
| **Menton** (Piedmont until **1860**) | **Rosset** Baudoin cluster | SR marriages pinned; **Menton baptisms** + **Menton état civil** on FS catalog (search **Menton** / **Intemelia**) |
| **La Trinité / Trinità Vittorio** | **Giovanna Baudoin** godmother **1853**, domicile | Separate parish from **S. Bart.** / **SJ** — civil commune **La Trinité** |
| **Gairaut**, **Saint-Roch**, other Nice quartiers | Collateral **Baudoin** baptisms | **9102904** / **9101673** Gairaut samples only |

### B. **Cross-border Liguria** (migrations common)

| Area | FS catalog hints (Nov 2026) |
|------|-----------------------------|
| **Ventimiglia**, **Bordighera**, **Vallecrosia**, **Grimaldi**, **Bevera** | **Imperia** parish registers **1838–1865** (multiple `olib:` items) |
| **Oneglia / Porto Maurizio** | San Giovanni Battista registers **1838–1864** |
| **San Remo**, **Pigna**, hinterland | Imperia civil **1805–1910** (indexed **Maddalena Baudoin** etc.) |

**Method:** Browse **B** / **G** index pages for **Giuseppa / Josepha / Giuseppina Baudoin** **1815–1840**, then register acts — same playbook as Nice SJ.

### C. **France outside 06** (lower priority)

Only if **marriage act** or **death** later cites another département. Indexed FS **Baudoin** births are dense in **Saône-et-Loire**, **Var**, **Isère**, etc. — **no** link to **Carlo Bottin × Giuseppa** yet.

## Record types that beat “birth search”

1. **Marriage Carlo × Giuseppa** (any parish / **AD06** civil **1830–1853**) — often gives **age**, **parents**, **birth parish** (“origine”, “né à”).
2. **Death / burial of Giuseppa** (if after civil registration) — **AD06** death register may state **lieu de naissance**.
3. **Second marriage or sibling acts** — **Onorato**, **Honoré**, **Marguerite**, **Menton Rosset** sisters.
4. **Consular / naturalization** — only if later emigration evidence appears (none in vault yet).

## Search backlog (agent FS / AD06)

| P | Action |
|---|--------|
| **1** | **Carlo × Giuseppa marriage (1845–1853)** — full playbook: [nice-carlo-giuseppa-marriage-hunt-2026.md](nice-carlo-giuseppa-marriage-hunt-2026.md). **AD06** / FranceArchives (VPN if needed): **Nice** + **Menton** + **La Trinité** **mariages**; **AGAM** for year hint. FS gaps: Menton **8948781** **665–677**, SJ **9103114** **280–360**. |
| **2** | FS **Imperia** parish films — **Ventimiglia**, **Oneglia**, **Bordighera** baptisms **1830–1840**, letter **B**. |
| **3** | **Menton** parish / civil — baptisms for **Joseph × Julia Rosset** children (**Aloysia**, **Maria**, seek **Giuseppa**). |
| **4** | **La Roquette** — baptisms for **Marguerite** / **Clementia** generation; may reveal **Giuseppa** sibling. |
| **5** | Keep **9101620** weak lead **Josepha Francisca 1822** — obtain act from **AD06** SJ bapt **vol. 14** (not on FS register). |

## CLI examples (indexed search — expect noise)

```bash
.venv/bin/python scripts/fs_search.py records --surname Baudoin --given Giuseppa --birth-year 1830 --birth-range 25
.venv/bin/python scripts/fs_search.py records --surname Baudoin --birth-place Ventimiglia --birth-year 1830 --birth-range 30
.venv/bin/python scripts/fs_search.py catalog --place Imperia
```

Capture any on-target hit in this memo + corpus; do **not** treat homonym **Baudoin** rows as I139 without parish act.

---

## Pass log — Menton civil + SJ marriages **9103114** (Nov 2026)

### FamilySearch films opened

| Catalog | DGS | Content |
|---------|-----|---------|
| **607934** [3] | **8948781** | Menton **mariages 1825–1860** — fetch **50** ≈ **Dec 1826**; **400** ≈ **Jun 1842**; **600** ≈ **Sep 1850** (syndic **Bottini**, not Bottin×Baudoin) |
| **607934** [0] | **8950313** | Menton **naissances 1814–1834** — fetch **30** ≈ **Jul 1815**; **550** ≈ **Apr 1825**; **650** ≈ **Apr 1827** — **no Baudoin** row in sampled acts |
| **287685** [14] | **9103114** | Saint-Jacques **mariages 1842–1860** — fetch **60** ≈ **Jun 1843**; **~25 acts/fetch** in mid-book |

**9103114 anchor map (approx.):** **160** → **Aug 1845**; **300** → **Aug 1849**; **340** → **Jul 1850**; **360** → **Jan 1851**; **380** → **Oct 1851**; **400** → **Feb 1852**; **450** → **Apr–May 1853**.

### Findings (collateral — **not** Carlo × Giuseppa)

| Date | Event | Detail | Image |
|------|-------|--------|-------|
| **8 Oct 1851** | **Antonio Baudoin** × **Teresa Baudoin** | Groom **f.** def. **Pietro** × **Maria Carke**; bride **f.** **Luigi** × **Costanza Gianaud** — all **Nizza**, par. **S. Giacomo** | [sj-mat-00380.jpg](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00380.jpg) |
| **24 Feb 1852** | Marriage **Balestra** × **Giuseppa** (widow) | Witness **Alessandro Baudoin**, **44** | [sj-mat-00400.jpg](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00400.jpg) |
| **1852–1853** | **Sacerdote Baudoin**, vice-curato | Officiates / signs SJ acts (e.g. **Jul 1852**, **May 1853**) | [00410](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00410.jpg), [00450](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00450.jpg) |
| **23 Apr 1853** | Marriage **Martin** × **Reinié** | Witness **Alessandro Baudoin**, **45**, signed | [00450](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00450.jpg) |
| (on reel) | **Drap** extract **1813** | **Giacomo Baudoin** × **Francesca Grinda**, par. **S. Giovanni Battista**, **Drappo** | [00430](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00430.jpg) |

**I139 / Carlo × Giuseppa:** Sampled **1851–May 1853** SJ register spreads — **no** **Bottin × Baudoin** (nor **Carlo × Giuseppa**) act. Julien bapt. **1 Jul 1853** S. Bart. still implies marriage **≤1853** — may be **S. Bartolomeo**, **civil Nice**, **La Trinité**, or **Menton**, not SJ.

**Menton births (1825–1827 sample):** Cross-border parents routine (**Ventimiglia**, **Rapallo**, **Nice**); **no Baudoin** birth act in probes — **Joseph × Julia Rosset** children still need **1830–1832** band (**nai** fetch **~700+** estimated from **650** = Apr 1827).

### Pass log — cont. (Nov 2026)

| Finding | Detail |
|---------|--------|
| **Menton 688 acts 22–24** | Human transcript: **22** Morro→**Jeanne Marie**; **23** **6 Mar** Joseph→**Étienne** (male) — **retract** prior **Josephe×Jean Baudoin/Felicité** misread; see **685** rectification — [688-context](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/nai-00688-context.jpg) |
| **Menton mariages 8948781 Jan–Jul 1853** | **678–684** — **no** **Carlo×Giuseppa** (collateral **Honoré Baudoin** witness **May 1853** [682](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/mat-00682.jpg)) |
| **Menton 1829 collateral** | **Honoré Baudoin** birth; witness **Julien Bottin**, tailleur — [695](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/nai-00695.jpg) |
| **9103114 Feb–Sep 1853** | **No** **Carlo Bottin×Giuseppa Baudoin**; **Jul 1853** acts present (**Sacerdote Baudoin** officiating) |
| **Claudina×Guinda 29 Sep 1853** | **Giovanni Battista Baudoin×Devota Gastaud**; bride nat. **Curbio** (Gorbio); witness **Alessandro** **45** — [460](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00460.jpg) |
| **Drap 9102858** | **Boneff×Ramart 1819**; **Beltran×Agatha Bottin 1820** |
| **Menton 8950313** | **700** = **1838** Baudoin births; **580–620** = **1826** |
| **Gorbio 218483** | **9103272** + **8006576** — hunt **Claudina ~1821** civil act |

## Birth hunt playbook (I139 — refocus Nov 2026)

**Target record:** Baptism or civil **naissance** naming **Giuseppa / Josepha / Josephine** **Baudoin** (or spelling variant), with parents identifiable, dated so she is **~18–35** on **1 Jul 1853** → birth **~1818–1835** (wider **1815–1838** in browse).

**Rules:** Human transcript or register photograph only — **no** promoting Cursor **Read** image captions to corpus. Every candidate needs **parents + date + place** copied from the act.

### Track A — Direct (find the birth)

| Step | Action | Why |
|------|--------|-----|
| **A1** | Transcribe **[685](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/nai-00685.jpg)** rectification (**acts 22–24**, **Baudoin**) + finish **688 act 24** + transcribe **[690](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/nai-00690.jpg)** **act 28** (**Marie Giuseppa** homonym) | Close open Menton **Mar 1828** band without vision |
| **A2** | **8950313** index-style browse: **B** births **1820–1835** — fetch by year band (**550**≈1825, **650**≈1827, **725**≈1829); grep saved JPGs only after **human** skim | Menton civil not fully swept for **Baudoin** female names |
| **A3** | **9101620** / **9101622**: pull **register** for **Josepha Francisca**, **12 Jun 1822** (index [744](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj1620/sj-bapt-idx-B-00744.jpg)) — **only** homonym in SJ **B** index that fits age | Must confirm **Aloysio × Icart** on act; link to Carlo optional |
| **A4** | **Sainte-Réparate** + **La Trinité** bapt indexes **1815–1835** (catalog via `fs_search.py catalog --place Nice` / AD06) | She domiciled **S. Bart.** by 1853; birth parish often differs |
| **A5** | **Imperia** side: **Ventimiglia**, **Bordighera**, **Oneglia** bapt **B** index **1815–1840** | Italo-Nissard name; indexed FS useless |

### Track B — Indirect (birth facts without the birth act)

| Step | Action | Why |
|------|--------|-----|
| **B1** | **Carlo Bottin × Giuseppa Baudoin** marriage — AD06 Nice + Menton + **La Turbie** **9102872**; SJ **9103114** **1842–1850**; S. Bart. **≤1850** | Marriage acts give **ages**, **parents**, **origine** |
| **B2** | Sibling set **Joseph Baudoin × Julia Rosset** (Menton) — bapt/civil for **Aloysia**, **Maria**, seek **Giuseppa** | Same father line as **Pierre×Molinari 1836** |
| **B3** | **Claudina** civil birth **~1821** Gorbio (**8006576** / **9103272**) — parents **JB × Devota Gastaud** | If Giuseppa is sister, birth window + parish |
| **B4** | **Onorato × Belgrano** marriage + **1843** Maria Veronica act — extract **Giuseppa** as mother/sister/godparent elsewhere | S. Bart. cluster same generation |

### Accept / reject

- **Accept as I139 birth** only if act matches **Giuseppa/Josepha** + **Baudoin** + plausible age + (later) consistent with **1853** mother name or **B2/B1** parent names.
- **Reject:** **Giuseppa Bottin/Bottan**, **1844** Benedetto child, **1839** Bovit index ghost, **Barbé** Latin lines unless surname is clearly **Baudoin** on Italian act.

### Next from this pass (execution order)

1. **A1** (your transcripts **685** + **690** act 28).
2. **A3** (SJ **1822 Josepha Francisca** register pull).
3. **B1** (marriage — AD06 + SJ **1842–1850**).
4. **A2** + **B2** (Menton **Joseph×Rosset** children).
5. **A5** if **A1–A4** dry.

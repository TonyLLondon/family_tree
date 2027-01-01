# Carlo Bottin × Giuseppa Baudoin — marriage hunt (1845–1853)

> **Corrected 1 January 2027.** These notes rested on machine readings. The images have been read again, and the wrong items below are corrected. See [Readings withdrawn](../sources/corpus/nice-baudoin-giuseppa-search-2026/reference.md#readings-withdrawn). The Carolus baptised at S. Bartolomeo in 1829 was a Bottau, a separate surname ([entry](../sources/corpus/nice-bottin-carlo-baptism-1829/reference.md)).

**Anchor:** [Julien 1853](../sources/corpus/nice-bottin-giuliano-baptism-1853/reference.md) — parents **Bottin Carlo** × **Baudoin Giuseppa**, dom. **S. Bartolomeo**. A marriage act in this window should give **ages**, **parents**, and often **né à / nato a** for both — the fastest path to Giuseppa’s birth.

**Strategy:** (1) **AD06 / FranceArchives** Nice + Menton **mariages**; (2) finish **FamilySearch** gaps; (3) **AGAM** index as a name check (not primary evidence).

---

## A. Archives départementales (AD06) — primary upgrade

**Portal:** [archives06.fr](https://archives06.fr/) — menu **Rechercher → Recherche guidée → État civil**.

**Access (Nov 2026):** AD06 may block non‑France IPs; use **VPN (France)** or [FranceArchives](https://francearchives.gouv.fr/) with **Lieu de conservation → Archives des Alpes-Maritimes** (same numerized registers in many cases).

### Communes to search (mariages, **1845–1853**)

| Commune | Why |
|---------|-----|
| **Nice** | Carlo dom. **S. Bartolomeo** by 1853; civil register **1814–1860** is the main municipal book (not the same as parish **173771** item 2 only). |
| **Menton** | Home of Joseph Baudoin and Julia Rosset, whose children married in Nice in 1832, 1833 and 1836. |
| **La Turbie** | Birthplace of Claudina Baudoin, who married at Saint-Jacques in 1853; FS **9102872** covers 1814–1837. |
| **La Trinité** | **Giovanna Baudoin** godmother **1853**, dom. Trinità — marriage may be there. |

### AD06 workflow (repeat per commune)

1. **État civil → Mariages**, years **1845–1853** (or **1840–1855** if UI is year-bounded).
2. Open the register whose **years** cover the band; note **cote** (e.g. greffe **E** series or **5 Mi** parish overlap).
3. If a **table décennale** exists for **1853** or **1842–1852**, search **Bottin** / **Baudoin** columns first.
4. For each hit: save **cote + vue**, vision-transcribe **époux / épouse / âge / parents / né à** into [corpus reference](../sources/corpus/nice-baudoin-giuseppa-search-2026/reference.md).

### Nice civil vs parish on FS

| Source | Catalog | FS online? |
|--------|---------|------------|
| **S. Bartolomeo** parish *matrimoni* **1842–1860** | **173771** [2] | **9101673** — **mostly unread**; no act of 1850 held |
| **Nice commune** état civil **1558–1902** | **205179** | **`films` empty in API** — use **AD06**, not FS CLI |
| **Saint-Jacques** *matrimoni* **1842–1860** | **287685** [14] | **9103114** — partial sweep below |

---

## B. AGAM-06 (index only — find year, then AD06 act)

**URL:** [actes.agam-06.com](https://actes.agam-06.com/actes/index.php?init=N&xtyp=M) — **NICE (1814-1860) Mariages** (~13k acts).

Use to learn **year** (and sometimes parish hint) for **Bottin** groom + **Baudoin** bride, then pull the **register image on AD06**. AGAM rows are **not** evidence until matched to the register act in corpus.

---

## C. FamilySearch — remaining gaps (Nov 2026)

### What has really been read

An earlier version of this section listed S. Bartolomeo 1850–1853, Saint-Jacques February–September 1853 and Menton January–July 1853 as negative and not to be swept again. **That was wrong: only parts were read.**

| DGS | Acts read, none of them Bottin × Baudoin | Not read |
|-----|------------------------------------------|----------|
| **9101673** S. Bartolomeo | 1842, 1843 and 1848, complete by index; 1851 nos. 14–15; 1852 nos. 2, 3, 8, 9, 12, 13; 1853 nos. 2–5; a few of 1844–1846 and 1849 | **All of 1847 and 1850**, and the rest |
| **9103114** Saint-Jacques | 57 numbered acts of 1842–1859; for 1853 nos. 8, 9, 18, 19, 28, 29, 38, 39, 48, 49 | At least 39 acts of 1853, and most of 1842–1852 |
| **9102908** Sainte-Réparate | 1852 nos. 68–69; one act of December 1853 | The rest of 1852 and 1853 |
| **8948781** Menton | 1849 nos. 1, 32, 33; 1850 nos. 25–26; 1851 nos. 22, 23, 29, 30; 1852 nos. 7, 8, 12, 13, 19, 20, 24–26, 32, 33; 1853 nos. 3–15, 21 or 22, 28–30 | The rest |

The full lists are in the [search notes](../sources/corpus/nice-baudoin-giuseppa-search-2026/reference.md).

| Image | What it shows |
|-------|---------------|
| [mat-00650](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/mat-00650.jpg) | Menton, 21 April 1852, act 8, Coras × Parro[?] |
| [mat-00670](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/mat-00670.jpg) | Menton, 1852, acts 32–33 |
| [sj-mat-00380](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00380.jpg) | Saint-Jacques, 8 October 1851, Antonio Baudoin × Teresa Baudoin |
| [sj-mat-00400](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00400.jpg) | Saint-Jacques, February 1852, acts 16–17 |
| [sj-mat-00420](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00420.jpg) | Saint-Jacques, 15 and 20 November 1852, acts 56–57 |

### Still open on FS (CLI `fetch`)

| DGS | Target | CLI band (approx.) |
|-----|--------|---------------------|
| **9101673** | **S. Bartolomeo 1850, 1851 nos. 1–13, 1852 and 1853 remainder** | **first choice**: the couple’s own parish; frames between 540 (1848) and 600 |
| **9102908** | Sainte-Réparate **1852–1853** | frames before and after **50** (October 1852) up to **100** (December 1853) |
| **8948781** | Menton mariages **Aug–Dec 1852** | **665–677** (between 650 Apr and 678 Jan 53) |
| **8948781** | Menton **Aug–Dec 1853** | **696–710** (after Jul 1853) |
| **8948781** | Menton **1845–1849** | **500–575** (sampled mid-band only) |
| **9103114** | SJ **1842–1850** | up to **440**; yearly indexes first. The frames held are samples |
| **9103114** | SJ **Oct 1852–Jan 1853** | **420–440** |
| ~~9101621~~ | ~~SJ groom index 1838–1855~~ | Does not exist. The film ends in 1837, and its B index is read and negative |
| **9102872** | La Turbie mariages **1814–1837** | if Nice/Menton dry |

```bash
# Menton marriage gap 1852 H2
.venv/bin/python scripts/fs_search.py fetch 'dgs:008948781.008948781_00665' -o sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/mat-00665.jpg

# SJ 1848-ish (adjust after index)
.venv/bin/python scripts/fs_search.py fetch 'dgs:009103114.009103114_00300' -o sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00300.jpg
```

---

## D. If marriage found — integration checklist

1. Vision-transcribe full act → `sources/corpus/nice-baudoin-giuseppa-search-2026/transcription-marriage-carlo-giuseppa-*.md`
2. Update [josephine-baudouin.md](../people/josephine-baudouin.md) + [charles-bottin.md](../people/charles-bottin.md) prose (Evidence section)
3. If parents + birth place on act → birth hunt becomes **one commune + one year band**
4. **family-tree.json** only after register image filed and parents match

---

## E. Working hypothesis if AD06 + FS stay negative

- Marriage **before 1845**. Charles’s age is unknown, now that the 1829 baptism is a Bottau’s
- **Parish ≠ commune of domicile** (e.g. **Ste-Réparate**, **La Trinité**, **Villefranche**)
- **Civil-only** in Nice greffe while parish books omit the couple
- **Name forms:** **Charles** / **Carlo**, **Giuseppa** / **Josèphe** / **Josephine** on civil French act

Order of work: **S. Bartolomeo 1850–1853** on 9101673, then the yearly indexes of Saint-Jacques (9103114), then Sainte-Réparate 1852–1853 (9102908), then AD06.

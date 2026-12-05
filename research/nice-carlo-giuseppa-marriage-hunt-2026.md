# Carlo Bottin × Giuseppa Baudoin — marriage hunt (1845–1853)

**Anchor:** [Julien 1853](../sources/corpus/nice-bottin-giuliano-baptism-1853/reference.md) — parents **Bottin Carlo** × **Baudoin Giuseppa**, dom. **S. Bartolomeo**. A marriage act in this window should give **ages**, **parents**, and often **né à / nato a** for both — the fastest path to I139’s birth after the Menton manuscript dead-end.

**Strategy:** (1) **AD06 / FranceArchives** Nice + Menton **mariages**; (2) finish **FamilySearch** gaps; (3) **AGAM** index as a name check (not primary evidence).

---

## A. Archives départementales (AD06) — primary upgrade

**Portal:** [archives06.fr](https://archives06.fr/) — menu **Rechercher → Recherche guidée → État civil**.

**Access (Nov 2026):** AD06 may block non‑France IPs; use **VPN (France)** or [FranceArchives](https://francearchives.gouv.fr/) with **Lieu de conservation → Archives des Alpes-Maritimes** (same numerized registers in many cases).

### Communes to search (mariages, **1845–1853**)

| Commune | Why |
|---------|-----|
| **Nice** | Carlo dom. **S. Bartolomeo** by 1853; civil register **1814–1860** is the main municipal book (not the same as parish **173771** item 2 only). |
| **Menton** | Baudoin cluster; couple may have married there before moving west. |
| **La Turbie** | Between Nice and Menton; FS **9102872** if AD06 thin. |
| **La Trinité** | **Giovanna Baudoin** godmother **1853**, dom. Trinità — marriage may be there. |

### AD06 workflow (repeat per commune)

1. **État civil → Mariages**, years **1845–1853** (or **1840–1855** if UI is year-bounded).
2. Open the register whose **years** cover the band; note **cote** (e.g. greffe **E** series or **5 Mi** parish overlap).
3. If a **table décennale** exists for **1853** or **1842–1852**, search **Bottin** / **Baudoin** columns first.
4. For each hit: save **cote + vue**, vision-transcribe **époux / épouse / âge / parents / né à** into [corpus reference](../sources/corpus/nice-baudoin-giuseppa-search-2026/reference.md).

### Nice civil vs parish on FS

| Source | Catalog | FS online? |
|--------|---------|------------|
| **S. Bartolomeo** parish *matrimoni* **1842–1860** | **173771** [2] | **9101673** — **1850–1853 read: negative** |
| **Nice commune** état civil **1558–1902** | **205179** | **`films` empty in API** — use **AD06**, not FS CLI |
| **Saint-Jacques** *matrimoni* **1842–1860** | **287685** [14] | **9103114** — partial sweep below |

---

## B. AGAM-06 (index only — find year, then AD06 act)

**URL:** [actes.agam-06.com](https://actes.agam-06.com/actes/index.php?init=N&xtyp=M) — **NICE (1814-1860) Mariages** (~13k acts).

Use to learn **year** (and sometimes parish hint) for **Bottin** groom + **Baudoin** bride, then pull the **register image on AD06**. AGAM rows are **not** evidence until matched to the register act in corpus.

---

## C. FamilySearch — remaining gaps (Nov 2026)

### Already negative (do not re-sweep without new index hint)

| DGS | Band | Result |
|-----|------|--------|
| **9101673** | S. Bart. **1850–1853** | No **Bottin×Baudoin** |
| **9103114** | **Feb–Sep 1853** | No **Bottin×Baudoin** |
| **8948781** | Menton **Jan–Jul 1853** (678–684) | No **Bottin×Baudoin** |

### Swept this pass (still negative on sample)

| Image | Vision summary |
|-------|----------------|
| [mat-00650](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/mat-00650.jpg) | Menton **21 Apr 1852** — Corras×Poro |
| [mat-00670](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/mat-00670.jpg) | Menton **Dec 1852** acts 32–33 |
| [mat-00696](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/menton-civil/mat-00696.jpg) | Menton **10 Nov 1853** — Farina×Marenco |
| [sj-mat-00380](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00380.jpg) | SJ **Oct 1851** — Antonio×Teresa **Baudoin** |
| [sj-mat-00400](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00400.jpg) | SJ **Feb 1852** — no Carlo×Giuseppa |
| [sj-mat-00420](../sources/corpus/nice-baudoin-giuseppa-search-2026/images/sj3114/sj-mat-00420.jpg) | SJ **Nov 1852** — no Carlo×Giuseppa |

### Still open on FS (CLI `fetch`)

| DGS | Target | CLI band (approx.) |
|-----|--------|---------------------|
| **8948781** | Menton mariages **Aug–Dec 1852** | **665–677** (between 650 Apr and 678 Jan 53) |
| **8948781** | Menton **Aug–Dec 1853** | **696–710** (after Jul 1853) |
| **8948781** | Menton **1845–1849** | **500–575** (sampled mid-band only) |
| **9103114** | SJ **1842–1850** | **280–360** (380–420 = 1851–52 done sample) |
| **9103114** | SJ **Oct 1852–Jan 1853** | **420–440** |
| **9101621** | SJ groom index **Bottin** **1838–1855** | index tail **~339+** → register page → fetch |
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

- Marriage **before 1845** (Charles b. **1829** → could marry **~1848** at 19)
- **Parish ≠ commune of domicile** (e.g. **Ste-Réparate**, **La Trinité**, **Villefranche**)
- **Civil-only** in Nice greffe while parish books omit the couple
- **Name forms:** **Charles** / **Carlo**, **Giuseppa** / **Josèphe** / **Josephine** on civil French act

Next execution priority: **AD06 Nice mariages 1848–1853** (table décennale + register), then **8948781 665–677**, then **9103114 300–360**.

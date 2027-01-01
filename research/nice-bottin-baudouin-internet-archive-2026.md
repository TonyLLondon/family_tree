# Bottin / Baudouin — Internet Archive pass (Nice + Julien / Persia) (Nov 2026)

**Tooling:** `mcpbundles call archive-*-015 --server internet-archive` (see [.skills/internet-archive-research/SKILL.md](../.skills/internet-archive-research/SKILL.md)).

**Goals:**

1. **Gen 6 (Nice):** Find genealogies or local history naming **Charles / Carlo Bottin (I138)**, **Giuseppa / Josephine / Josèphe Baudoin (I139)**, or their parents.
2. **Julien (I77):** Re-scan IA (and Farsi OCR where indexed) for **Persia / arsenal / Freemasonry** material that might add **parentage** or missed biographical detail — parish act remains primary for Charles × Giuseppa.

### Name variants used in queries (French, Italian, AGAM)

| Person | French / civil | Italian parish (S. Bartolomeo) | Notes |
|--------|----------------|--------------------------------|-------|
| Julien | Julien Bottin | **Giuliano** Bottin | Baptism **1853** act **20** |
| Charles | Charles Bottin | **Carlo / Carolus** Bottin | *falegname* on **1853** act |
| Mother | Josèphe / Josephine **Baudouin** | **Baudoin Giuseppa** | AGAM index spelling |
| Surname | Baudouin | **Baudoin** (register) | The "Bottin Giuseppina" of 1839–1840 once noted here was a misreading; that act is Pietro Bottau |

**Outcome (Nice):** **No IA item gives a usable parent link for I139 or a Carlo × Giuseppa marriage.**

**Outcome (Julien / Persia):** **No new parent names.** Secondary sources repeat **French engineer**, **Alliance Française**, **Orient de Tehran (1898)**, **Réveil de l’Iran / Bidâri-e Irân (1906–07)** — same cluster as [Onnerfors](../sources/corpus/onnerfors-freemasonry-fraternalism-middle-east/). **Farsi** employment law on [Mashruteh wiki](http://mashruteh.org/wiki/index.php/%D9%82%D8%A7%D9%86%D9%88%D9%86_%D8%A7%D8%B3%D8%AA%D8%AE%D8%AF%D8%A7%D9%85_%D9%85%D8%B3%DB%8C%D9%88_%D8%A8%D9%88%D8%AA%D9%86) uses **مسیو بوتن** / **بوطن** — **no filiation**.

## Queries run (representative)

| Query | Total | Triage |
|-------|-------|--------|
| `Bottin Baudoin Nice` | 6 | **Noise** — *Almanach national* prison-directory lines “Baudoin … Nice” (official title), not surnames |
| `Bottin Nice` | 8 | Mostly **Michel Bottin** (historian) or **Librairie niçoise Jean-Claude Bottin** |
| `Josephine Baudoin` / `Giuseppa Baudoin` | high | **Louisiana / Belgium** genealogy; one **1885** welfare list “Calsamiglia Giuseppa, vedova di Baudoin Pietro” — not Nice parish evidence |
| `Honoré Bottin Nice` | 4 | **No** 1829 marriage hit |
| `Gilli Bottin Nice` / `Françoise Gilli Nice` | 0–2 | **No** family line; Nomaglio biblio lists **Gilli** among studied Nice-area surnames (bibliography only) |
| `Biographie niçoise Bottin` | 924 | Mostly unrelated “niçoise” token matches |
| `Nice historique Bottin` / `Baudoin` | 113 / 196 | Citations to **Michel Bottin** articles and journal name — **journal volumes not indexed as full-text runs on IA** |
| `identifier:mola-di-nomaglio… AND Bottin` | 1 | **Author** Michel Bottin, not surname cluster |
| `identifier:RepertorioGenealogicoDelleFamiglieCo` (djvu.txt grep) | — | **No** Bottin / Baudoin / Gilli entries |
| Local PDF grep `bub_gb_7Y4IAQAAIAAJ` | — | **0** Bottin/Gilli; **1** Baudouin = printer name (1802) |
| `Bottin Carlo Nice` / `Giuliano Bottin 1853` / `Baudoin Giuseppa` (alone) | low | **No** Nice parish cluster on IA |
| `Bottin Carlo falegame` / `Bottin Giuliano Carlo Giuseppa` | noise | Unrelated Italian **Carlo** / **Giuliano** |
| `Julien Bottin Tehran` (unquoted) | high | **Directory / Didot-Bottin** noise |
| `Bottin Lemaire Morel Tehran` | 560 | One hit: `iransconstitutio0000unse` — Alliance committee list (see Julien section) |
| `Entezam Bottin Surveillant` | 5 | **139510_202109** — lodge officers list (French OCR) |
| `مسیو بوتن` / `بوطن مهندس` (Farsi) | high | **False positives** on generic **مهندس** / **بوطن** (“homeland”); no Qajar Bottin contract beyond Mashruteh mirror |

## Julien Bottin — Persia, arsenal, Freemasonry (IA re-pass)

| Query / item | Result |
|--------------|--------|
| Vault [Onnerfors](../sources/corpus/onnerfors-freemasonry-fraternalism-middle-east/extracted.pdf.md) | **Julien Bottin** — Alliance committee; **1906** founding meeting host; **Orient de Tehran** **1898** with Entezam al-Saltaneh; **no parents** |
| [Contract](../sources/corpus/bottin-government-contract/transcription-translation.en.md) | Persian **مسيو ژولين بوتن** / **مسیو بوتن**; French **sujet français** only |
| `identifier:iransconstitutio0000unse AND Bottin` | 1 — “Julien Bottin, a French engineer; Jean-Baptiste Lemaire, musical…” (Alliance / schools context) |
| `identifier:139510_202109 AND Bottin` | 1 — **Premier Surveillant**, Julien Bottin; **Second Surveillant**, Entezam-ol-Saltaneh (Bidâri-e Irân founding meeting narrative); **no Nice / parents** |
| `Freemasonry Fraternalism Middle East Bottin` | **0** — Onnerfors book **not** on IA under that title |
| `Echo de Perse Bottin` | **0** — Morel’s gazette not indexed with Bottin |
| Open web (corroboration) | [La Revue de Téhéran, 2014](http://www.teheran.ir/spip.php?article1891=) — same lodge officer list as Onnerfors; **responsable des orchestres de l’armée iranienne** for Bottin |

**Parentage implication:** Julien’s **Tehran career** sources describe a **mature professional** (engineer, colonel on contract, mason). None cite **Charles**, **Giuseppa**, or Nice parish filiation. If parent names appear anywhere, likely **1884 marriage** (Tehran consular / Armenian rites), **NLAI** duplicate of War Ministry contract, or **Grand Orient** membership papers — not IA full-text.

## Items checked in depth

| Identifier | Why opened | Result |
|------------|------------|--------|
| [Biographie niçoise, Internet Archive](https://archive.org/details/bub_gb_7Y4IAQAAIAAJ) | *Biographie niçoise ancienne et moderne* | ~25 MB PDF downloaded; text search **negative** for Bottin/Gilli/Giuseppa |
| [Repertorio genealogico delle famiglie, Internet Archive](https://archive.org/details/RepertorioGenealogicoDelleFamiglieCo) | Piedmont–Savoy noble repertory | **No** relevant surnames in djvu.txt |
| [Nice, Sainte-Réparate, 1687, Internet Archive](https://archive.org/details/NiceSainteReparate1687) | Cathedral marriage act scans | **Franco-Bora** project only; **no** Bottin/Baudoin |
| [Mola di Nomaglio, bibliography of Subalpine families, vols 1–5](https://archive.org/details/mola-di-nomaglio-primi-5-volumi-della-bibliografia-famiglie-subalpine) | Subalpine family bibliography | Points to **Joseph Casal** and ***Nice historique*** pieces — **targets for off-IA holdings** |

## Shelved leads (not on IA or not OCR-useful)

1. **Joseph Casal** — *Généalogie et histoire des familles de l'ancien comté de Nice et des Alpes-Maritimes* (cited via Nomaglio bibliography). **Metadata search on IA: no hit.** Try AD06, [Bibliothèque Louis Nucéra](https://www.nice.fr/fr/culture/bibliotheques/bibliotheque-louis-nucera), or Academia Nissarda reprints.
2. ***Nice historique*** (Academia Nissarda) — frequently **cited** on IA inside other books; **individual fascicles not found** via `title:(Nice historique)` metadata (only unrelated “historique” titles). Family-specific monographs may exist in print only.
3. **Michel Bottin** — historian of Nice (port, annexation); IA holds **bibliography references**, not parish extracts for artisan **Bottin** lines.
4. **Biographie niçoise** — if our line were “remarkable” burghers, they would likely appear here; **absence supports** (but does not prove) non-notability rather than OCR gap.

## Relation to parish work

Primary track unchanged: [nice-baudoin-giuseppa-search-2026](../sources/corpus/nice-baudoin-giuseppa-search-2026/reference.md), [nice-bottin-baudouin-familysearch-2026](nice-bottin-baudouin-familysearch-2026.md).

## Next IA tries (one query at a time)

```text
# Nice / Gen 6
identifier:annalesalpesmaritimes* AND Gilli
Joseph Casal Nice familles
Bottin falegname Nice
Baudoin Rocchetta Nice
Bottin Carlo Giuseppa Nice
# Julien / Persia (if new identifiers appear)
identifier:139510_202109 AND Entezam
Ra.in mason Iran (metadata — Esmaïl Ra’in volumes)
Echo de Perse Morel (metadata title search)
# Farsi (expect noise; scope by identifier when known)
identifier:*mashruteh* بوتن
قانون استخدام مسیو بوتن
```

When a *Nice historique* identifier appears, scope with `identifier:… AND Bottin` before downloading PDF.

## Related vault paths

- Parish parents (primary): [nice-bottin-giuliano-baptism-1853](../sources/corpus/nice-bottin-giuliano-baptism-1853/reference.md) · [nice-baudoin-giuseppa-search-2026](../sources/corpus/nice-baudoin-giuseppa-search-2026/reference.md)
- Julien life: [people/julien-bottin.md](../people/julien-bottin.md) · [topics/freemasonry-orient-de-tehran.md](../topics/freemasonry-orient-de-tehran.md)
- FS pass log: [nice-bottin-baudouin-familysearch-2026.md](nice-bottin-baudouin-familysearch-2026.md)

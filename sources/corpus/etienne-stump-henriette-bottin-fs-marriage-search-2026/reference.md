# Étienne Stump × Henriette Bottin — marriage-register search (Dec 2026)

> **Filter error, noted 31 December 2026.** The searches here that used `f.recordType=3` or `--record-type marriage` did not search marriages. Tests of the search service show 0 = birth, 1 = marriage, 2 = death, 3 = census. A result of 0 from them does not count as a negative; they need repeating with code 1. A repeat was planned on 31 December 2026 but did not run, because FamilySearch was refusing requests (HTTP 429).

**Date:** 27 December 2026.  
**Question:** is there a civil or church marriage register, or a contemporary notice, for Étienne Stump and Henriette Bottin in 1909?

## Vault

The vault has no marriage act, parish entry, or civil register image for this couple.

Held family material:

- Henderson / family chart: Étienne Marc Theodore married Henriette Louise Bottin in **1909**. No place is printed on the chart extract.
- Album page labelled 1909 with photographs of Henriette and Étienne.
- `family-tree.json` union **F6**: `marriageDate` **1909**, no `marriagePlace`.
- Person pages: Henriette married Étienne in 1909. A civil register image was already marked as wanted.

## FamilySearch indexed records

CLI `fs_search.py records` to `hr/v2/personas` timed out (WAF). The signed-in browser-fleet profile **`familysearch`** ran the same searches.

| Query | Facet | Results |
|-------|-------|---------|
| Etienne Stump, exact; spouse Bottin, exact; marriage 1908–1910 | Marriage (`f.recordType=3`) | **0** |
| Henriette Bottin, exact; spouse Stump; marriage 1908–1910 | Marriage | **0** |
| Etienne Stump, exact | Marriage | **0** |
| Henriette Bottin, exact | Marriage | **0** |
| Etienne Stump, exact, any record type | — | **1** — Venezuela Catholic Church Records; Etienne Stump as father of Armando. Not this man. |
| Henriette Bottin, exact, any record type | — | **34** — France, Belgium, Germany, and one United States immigration hit. None named Tehran, 1909, or Stump. |

Signed in as the vault FamilySearch account. Zero marriage hits are a coverage result for the indexed collections, not a failed login.

## FamilySearch catalogue

| Place / keywords | Result |
|------------------|--------|
| Keywords `Tehran marriage` | **0** |
| Place Tehran | **4** — newspapers and obituaries only |
| Place Iran, Church records | **1** — Church of England chaplaincy, Julfa, parish-register transcripts **1875–1878** |
| Place Iran, Civil registration | **5** — British consulate registers at Birjand, Meshed, Rasht, and Tabriz. No Tehran civil marriage series. |

## Family Tree (secondary)

Tree search for Etienne Stump returns **Etienne Marc Theodore Stump**, 1880–1951, tree id **GWGC-HMS**, spouse **Henriette Bottin** **GWGC-WTH**, marriage **1909**, no marriage place. The person page lists two children on that couple view (Robert and Jacques). The single attached source is a Find a Grave index entry, not a marriage register.

Tree ids are breadcrumbs. They are not evidence of the marriage.

## Iran Press Archive

Logged-in IRDC searches on 27 December 2026. The archive’s press run begins in 1921, so a 1909 Tehran newspaper notice would not be in this catalogue.

| Query | Total | Reading |
|-------|------:|---------|
| `"هانریت بوتن"` | 0 | no phrase hit |
| `استمپ ازدواج` | 0 | no hit |
| `بوتن` | 290 | OCR noise; page 1 has no 1909 Stump marriage |
| `بوتین` | 284 | OCR noise; page 1 has no 1909 Stump marriage |
| `هانریت` | 242 | OCR noise; page 1 has no Stump marriage |

Public web searches for the couple’s names and a 1909 Tehran marriage returned dental biographies and the French consular finding aids, not a marriage notice.

## French consular civil registers

Henriette was born in Tehran and is described on a Swiss passport (it reads "2 Juin 1886, à Téhéran (Perse)") *signalement*. A French consular marriage in Tehran is a plausible register, if the couple registered there.

| Holding | Cote | What it covers | Online |
|---------|------|----------------|--------|
| CADN Nantes, primata | **216EC/3** | Tehran civil acts **1893–1936** | finding aid only; no digitized images on the catalogue page |
| La Courneuve, duplicata | **486QO/272/1** | Tehran **1901–1916**, including **1909**; **1910** is marked *néant* | finding aid only; the 1900–1925 name index is a reading-room tool |
| La Courneuve, duplicata | **172QO/363** | Tehran **1892–1899**, **311** digitized images | too early for a 1909 marriage |

The Archives diplomatiques name search for `Bottin Stump Téhéran` returned no hits. ANOM’s overseas civil-register site does not cover Tehran.

## Swiss representation and civil registers

Switzerland had no consulate in Tehran in 1909. The Federal Department of Foreign Affairs dates the first Swiss representation there to 1919–1920: an honorary consulate opened on 1 August 1920. Until then Swiss nationals in Persia were protected by other European missions.

The Federal Council decree of 29 March 1921 (AS 37 227) gave civil-registrar functions to the Swiss consulates in Shanghai and Tehran. The Federal Office of Justice lists the Tehran registers as births **1922–2005**, marriages **1921–2002**, and deaths **1923–2002**. A 1909 marriage would fall before those books.

Swiss Federal Archives online catalogue, 27 December 2026, signed-out search:

| Query | Hits | Reading |
|-------|------|---------|
| `Teheran Eheregister` | **1** | *Eheregister mit 4 Eintragungen*, **1953**, `E2200.141-02#1978/20#2*`. Too late for 1909. |
| `Teheran Zivilstandsregister` | **0** | no title hit |
| `Teheran Zivilstand` | **0** | no title hit |
| `Bottin Teheran` | **0** | no hit |
| `Stump Teheran` | **2** | personal dossiers below |
| `Henriette Stump` / `Henriette Bottin` / `Henriette Teheran` | **0** | no hit |
| `Bottin` | **8** | Didot-Bottin directories and unrelated Bottin names; none Tehran Stump |
| `E2200.141-02#B.33` | **309** | Tehran *Immatriculation* series; **308** titles walked |

The two Stump hits are consular registration files of the Tehran representation, series *Immatriculation*:

| Title | Signature | File mark | Dates | Access |
|-------|-----------|-----------|-------|--------|
| Stump Etienne. | `E2200.141-02#1000/195#164*` | H.II.95 | 1936–1946 | Prüfung nötig; not digitized |
| Stump Théodore. | `E2200.141-02#1000/195#266*` | H.II.206 | 1936–1946 | Prüfung nötig; not digitized |

Those dossiers can name family members and addresses in the 1930s and 1940s. They are not a 1909 marriage act.

The same signed-out walk of series `E2200.141-02#B.33` found no dossier titled for Henriette, Bottin, Robert, Irene, Jacques, or Jean. Name searches for Robert, Irene, Jacques, and Jean with Teheran also returned **0**. Later Tehran series `E2200.141-03` returned **0** for `Stump`.

## Reading

The 1909 marriage still rests on the family chart, the album page, and the working tree. FamilySearch, IRDC, the Swiss finding aids, and the online French finding aids do not supply a civil or church register or a contemporary notice for this couple.

## Open gaps

- The Tehran French consular marriage register for 1909, if the couple registered there: primata **216EC/3** at Nantes, or duplicata **486QO/272/1**.
- The Swiss Tehran registration dossiers for Étienne (`E2200.141-02#1000/195#164*`) and Theodore (`E2200.141-02#1000/195#266*`), 1936–1946.

## Related

- [Étienne Stump](../../../people/etienne-stump.md) · [Henriette Bottin](../../../people/henriette-bottin.md)
- [Stump family chart](../stump-family-tree-chart/reference.md)

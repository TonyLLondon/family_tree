# DAZD scout — Sv. Šime (Boara line)

**Date:** 2026-12-26 · **Tool:** browser-fleet (`family-tree` profile).

## Parish registers (queue `boara-dazd-sv-sime-parish-registers`)

| Resource | Finding |
|----------|---------|
| [Vodič fond 0378](https://vodic.dazd.hr/dazd-0378/) | **HR–DAZD–378** *Matične knjige (1565.–1949.)* — inventory lists **Zadar–Sveti Šime** among parishes (with Sveti Stošija, Sveti Ilija, Građansko stanje, etc.). Target for 1849 marriage and Boara baptisms. |
| [Digital books — register-books](https://www.dazd.hr/en/books/register-books?mjesto=zadar) | **HR-DAZD-378** (~2,400 registers; portal copy confirms fond). **ZADAR105** lists **INV.BR.1527–1530, 1802–1804, 1853–1854, 2059, 2061, 2135, 2214** for **Zadar–Sv.Šime** (curl scrape 2026-12-26). |
| DAZD volume codes | **MKR** = baptisms (*rođenih*); **MKV** = marriages (*vjenčanih*); **MKM** = deaths (*mrtvih*). |
| Boara / Carobbi targets | **8 Aug 1849 marriage** — **captured** in [INV.BR.1529 MKV](https://www.dazd.hr/en/pregled/invbr1529/invbr1529zadar-svsimemkv1832-1857) folio 45 (`DSC_9877`) → corpus [boara-carobbi-sv-sime-marriage-1849](../sources/corpus/boara-carobbi-sv-sime-marriage-1849/). **Children baptisms ~1850–1870** → [1528 MKR](https://www.dazd.hr/en/pregled/invbr1528/invbr1528zadar-svsimemkr1845-1856), [1802 MKR](https://www.dazd.hr/en/pregled/invbr1802/invbr1802zadar-svsimemkr1857-1865). **Deaths:** Simeone **3 Apr 1896** → [2061 MKM](https://www.dazd.hr/en/pregled/invbr2061/invbr2061zadar-svsimemkm1875-1896); Vittoria **11 Dec 1902** → [2214 MKV](https://www.dazd.hr/en/pregled/invbr2214/invbr2214zadar-svsimemkv1885-1909) (death index volume label — verify folio). |
| Portal search UI | `#searchInput` on register-books did not surface “Šimun” in one fleet pass — inventory table is browse-only under **Town – zadar**. |
| [Diocese guide](https://vodic-nadbiskupija.dazd.hr/) | Site search **Boara** → no hits; **Šimun** → noisy family-fond matches, not župni registar. |

## Other lines (same session)

| Target | Result |
|--------|--------|
| IA `proche-orient-chretien_1972_22` | Restricted; **Borrow not available**. Local LCPDF filed 2026-12-26; readable PDF still on [BL / NYPL playbooks](../sources/wishlist/british-library.md). |
| TNA `C7315436` (Charles Knecht) | **Service Unavailable** (outage continues). |

## Next agent pass

1. Open fond **0378** inventory in vodič and note **signatura / kutija** for **Zadar–Sveti Šime** marriage 1849 and death 1896/1902 rows.
2. Map **ZADAR105** digital sub-codes to Sveti Šime volumes (if mirrored online) or request copies via [prijamni@dazd.hr](mailto:prijamni@dazd.hr).
3. Cross-link [Addobbati HR–DAZD–342](https://vodic.dazd.hr/dazd-0342/) (found via **Šimun** search on state vodič — collateral Zara family fond).

Playbook: [sources/wishlist/boara-carobbi-zara.md](../sources/wishlist/boara-carobbi-zara.md).

## Results, 31 December 2026

The Boara lived in the cathedral parish, so their births and deaths are in the Sv. Stošija volumes, not Sv. Šime. `scripts/dazd_search.py page` saves one viewer page.

| Volume | Read | Result |
|---|---|---|
| INV.BR.1514 marriages 1839–1852 | index, page 71 | [Boara × Bozich 1846](../sources/corpus/1846-marriage-boara-bozich-zara/reference.md). Index also has Giampieri × Vincenza Boara 1845 no. 32 and Travagini × Anna Maria Boara 1847 no. 23 |
| INV.BR.1518–1522 deaths 1835–1847 | indexes, except January–May 1839 | Lucia 1847 no. 159; Francesca Buara 1836 no. 246; no Giovanni Battista, no Giovanna |
| INV.BR.1523–1526 deaths 1847–1859 | indexes | Temistocle Boara 1855 no. 157 |
| INV.BR.1530 S. Simeone deaths 1832–1848 | 1832–33 index only | nothing |
| INV.BR.1786 births 1864–1867 | page 59 | [Ottilia and Alfonso 1865](../sources/corpus/1865-birth-ottilia-alfonso-boara-zara/reference.md) |
| INV.BR.1791 deaths 1859–1862 | page 29 | [Marianna 1860](../sources/corpus/1860-death-marianna-billicich-zara/reference.md) |
| INV.BR.1797 deaths 1893–1897 | page 99 | [Simeone 1896](../sources/corpus/1896-death-simeone-boara-zara/reference.md) |
| INV.BR.2213 deaths 1902–1908 | page 28 | [Vittoria 1902](../sources/corpus/1902-death-vittoria-carobbi-zara/reference.md) |

The online list has cathedral baptisms for 1569–1612 and from 1825. It has none for 1780 or 1820 and no cathedral marriage volume for 1819.

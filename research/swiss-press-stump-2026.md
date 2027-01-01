# Swiss press — “Stump” search fallbacks (30 Dec 2026)

Étienne Stump line: e-newspaperarchives.ch remained on Cloudflare managed challenge after CapSolver attempts (see [e-newspaper-cloudflare.md](e-newspaper-cloudflare.md)). Parallel catalogues:

## Le Temps archives (`letemps_search.py search "Stump"`)

All ten hits read on 30 December 2026:

| Issue | What the page says |
|-------|--------------------|
| JDG 7 November 1951, p. 8 | **Death notice of Dr Etienne Stump** ([corpus](../sources/corpus/1951-journal-geneve-etienne-stump-death-notice/reference.md)) |
| JDG 17 and 31 August 1909, p. 5 | M. Stump, newspaper seller at Interlaken ([corpus](../sources/corpus/letemps-jdg-1909-stump-articles/reference.md)) |
| GDL 4 December 1946; JDG 14 February 1947 and 2 February 1948 | Niklaus Stump, cross-country skier |
| GDL 16 and 17 October 1947 | Golden wedding of Ernest Stump-Wyss, retired railway workshop hand at Yverdon (relationship unknown) |
| JDG 8 February 1955 | Admiral Stump, US Pacific Fleet |
| JDG 8 November 1960, p. 9 | Théodore Stump resigns as Liberal municipal councillor of Thônex (possibly Étienne's son; unconfirmed) |

The quoted search `"Etienne Stump"` returns only the 1951 notice.

Further searches the same day:

- `"Henriette Stump"`: one hit, JDG 6 July 1930, Robert and Henriette Stump at the Geneva School of Fine Arts ([corpus](../sources/corpus/1930-journal-geneve-beaux-arts-henriette-robert-stump/reference.md)).
- `"Vera Stump"`: no results.
- `Stump Téhéran`, `"Madame Stump" Téhéran`, `Stump Doret`: the archive matches any one word. No further Stump was found by text recognition on the other pages opened (1923, 1924, 1941, 1945, 1952, 1958, 1966, 1997).
- No second notice, obituary or thank-you for November 1951 turned up in these searches.

Vera, searched under her own name (Le Temps, 30 December 2026):

- `"Vera Obolensky"`: no results.
- `"Princesse Obolensky"`, `Obolensky Téhéran`, `Obolensky peinture Genève`, `Nemtchinoff Téhéran`: any-word matches. The two pages opened concern other people: the suicide of a former prefect of Petrograd in Paris (JDG 17 February 1924) and a Soviet delegate Obolensky at Geneva (JDG 13 May 1927). The remaining hits were not opened.
- No fuller form of her name (patronymic or middle name) is in the vault: Princess Vera Obolensky, née Nemtchinova.

## Scriptorium BCU (`scriptorium_search.py search "Stump" --year-from 1900 --year-to 1912 --limit 12 --json`)

Romandie newspapers and directories; many hits are address-book noise — filter by title and `highlight` on promising `item` ids. Example viewers:

- https://www.scriptorium.ch/zoom/360940/view — *Journal de Morges*, 1900-10-16
- https://www.scriptorium.ch/zoom/170205/view — *Indicateur vaudois* 1901 (large directory; verify in-document match)

## Marriage notice, 1908–1910 (searched 31 December 2026)

No notice of the marriage of Étienne Stump and Henriette Bottin was found.

- **Scriptorium:** `Stump Bottin`, `Henriette Bottin`, `Bottin Téhéran`, `Stump Téhéran`, `Etienne Stump`, `Stump dentiste Perse`, `Stump mariage Aubonne`, 1907–1912. Only the three family notices already held: 7 April 1908, March 1910 and November 1911 (son Théodore's birth, also printed at Aubonne, Bière and in *L'ami de Morges*). `Stump` alone in 1909 gives 30 or more hits, which were not opened.
- **Le Temps:** `Stump Bottin` and `Stump Téhéran`. The 1909 hits are the Interlaken newspaper seller.
- **Gallica:** `"Mlle Bottin" Téhéran` gave nothing relevant on the first page. A search with both surnames failed to load, so Gallica is not a full negative.
- **DIGAR (Reval):** two searches returned only the site's empty page. Not a negative.

**When they married.** The Yverdon notice of April 1908 names "Monsieur Etienne Stump, à Téhéran" alone. The Reval papers' notice for Louise Stump, March 1910, names Dr Etienne Stump **and wife** in Tehran ([2005 report](../sources/corpus/estonian-biographical-center-stump-report-2005/reference.md)). That is contemporary support for the family's date of 1909.

## e-newspaperarchives.ch

Still blocked until `cf_clearance` on profile `enewspaper` or working CapSolver `AntiCloudflareTask` proxy string.

## Follow-on searches

- Le Temps: death notices for Henriette and Vera; `Stump Téhéran`.
- Scriptorium: `Étienne` / `dentiste` in Vaud titles; `--title` filters per script help.
- DIGAR (Reval) already tested for Baltic line — not Swiss.
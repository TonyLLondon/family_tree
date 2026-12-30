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

## e-newspaperarchives.ch

Still blocked until `cf_clearance` on profile `enewspaper` or working CapSolver `AntiCloudflareTask` proxy string.

## Follow-on searches

- Le Temps: death notices for Henriette and Vera; `Stump Téhéran`.
- Scriptorium: `Étienne` / `dentiste` in Vaud titles; `--title` filters per script help.
- DIGAR (Reval) already tested for Baltic line — not Swiss.
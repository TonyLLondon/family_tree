# Irish registers — Matthew White × Catherine Byrne (Carlow line)

Working memo (29 December 2026). Fold stable conclusions into `people/*.md` and corpus `reference.md`.

## Targets

| Need | Why |
|------|-----|
| Marriage Matthew/Mathew White and Catherine Byrne | Done: Wexford, 20 September 1832 |
| Carlow RC baptism images for William (1843) and siblings | Done: see the register results below |
| Catherine Byrne origin (Wicklow) | Marriage or baptism may name a Byrne home parish |

## Tools added

| Script | Route | Role |
|--------|--------|------|
| [`scripts/irish_genealogy.py`](../scripts/irish_genealogy.py) | HTTPS GET, paced | Civil + church **index** search; civil `view` and PDF download |
| [`scripts/nli_registers.py`](../scripts/nli_registers.py) | `browser-fleet` profile `family-tree` | Parish list, volume inventory, register viewer URLs |

**FamilySearch** stays on `fs_search.py` (index already filed in [`1843-baptism-william-white-carlow`](../sources/corpus/1843-baptism-william-white-carlow/reference.md)); images remain centre-restricted on the queue.

## IrishGenealogy.ie (curl / script)

robots.txt allows automated search. Church index coverage is **incomplete** for many RC parishes (see Enright Monkstown control in [`enright-catherine-1871-search-2026`](../sources/corpus/enright-catherine-1871-search-2026/reference.md)).

Searches run 29 December 2026:

| Query | Result |
|-------|--------|
| Church marriage, Matthew/Mathew White, Carlow or Co. Carlow, 1825–1837 | No results |
| Church marriage, Catherine Byrne + spouse Matthew White, Co. Carlow | No results |
| Church marriage, Byrne, Co. Wicklow, 1820–1837 | No results |
| Church baptism, William White, Carlow, 1840–1845 | **3 hits — all Church of Ireland (COI), not RC** (e.g. Leighlinbridge 3 Sep **1844**, Dunleckney) |

**Takeaway:** irishgenealogy is useful for **civil** images (see O'Shea death) and some **COI** church rows; it does **not** currently surface the Carlow **RC** White baptisms already known from FamilySearch.

## registers.nli.ie (browser-fleet)

- **curl / Claude-class user agents:** 403 (queue documents this).
- **Headed Chrome (`family-tree`):** site loads; parish search works after cookie accept.

**Carlow RC parish** (`parishes/0697`):

| Microfilm | Volume id | Content | Covers |
|-----------|-----------|---------|--------|
| 04193 / 03 | vtls000634424 | Baptisms | 1820 – 19 Aug 1834 |
| 04193 / **05** | **vtls000634425** | **Marriages** | **1 Jan 1820 – 17 Jun 1845** (50 images) |
| 04193 / **04** | **vtls000634426** | **Baptisms** | **22 Aug 1834 – 29 Jun 1845** (101 images) |

William (29 Sep 1843) and siblings 1837–1840 sit in **04193/04** or the tail of **04193/03**. Parents' marriage should be in **04193/05** if solemnised at Carlow.

Viewer example: `https://registers.nli.ie/registers/vtls000634425?locale=en#page/1/mode/1up`

## Read on the register pages (30 December 2026)

| Entry | Result |
|---|---|
| William White, baptised 29 September 1843, Carlow | **Found.** No. 281, 04193/04 page 84, entered late. [Transcription](../sources/corpus/1843-baptism-william-white-carlow/transcription-nli-baptism-william-1843.md) |
| Cornelius Shea, baptised 19 September 1856, Iveleary | **Found.** Last entry, 04795/02 page 54. [Transcription](../sources/corpus/1856-baptism-cornelius-shea-iveleary/transcription-nli-baptism-1856.md) |
| Five other White children, Carlow, 1837–1845 | **All found**, in 04193/04 pages 33, 42, 56, 69 and 100. Frederick is June 1845, five years after the index date, and a second Mary Anne (1842) is new. [Transcriptions](../sources/corpus/1843-baptism-william-white-carlow/transcription-nli-baptisms-white-children-1837-1845.md) |
| Marriage of Mathew Esmond White and Catherine Byrne | **Found at Wexford**, 20 September 1832, 04254/02 page 24. [Entry](../sources/corpus/1832-marriage-white-byrne-wexford/reference.md). Not at Carlow (October 1831 to October 1837) or Wicklow parish (September 1832) |

Readings filed earlier the same day (a marriage on 22 February 1837, "Arthur White of Pollerton", "Honora Leary") came from badly cropped images and were wrong.

`nli_registers.py capture` now saves the whole page at the viewer's full zoom. The earlier crops missed because the browser's screenshots are twice the size the page reports. The site's own download is only 1024 pixels wide.

**Other local crops:** 33 more screenshots from the old method were found, 9 in `manual/` and 24 in the script's cache. Each showed the website with a sliver of the page, or nothing. They are superseded by the whole pages and were moved to the Trash.

**How the marriage was found:** the FamilySearch index had it with no place shown (6PYF-8BQC). The raw record names the parish and the image number, and image 24 was viewer page 24 at the NLI. `fs_search.py detail` now prints both. The two numbers can differ by a page or two in other volumes.

**Wicklow parish marriages (06482/03):** the viewer's date labels are wrong by several years. Pages 48 to 50 hold 1831 to 1833, in two interleaved lists by the parish priest and the curate.

**Matthew's career:** [civil death registration](../sources/corpus/1866-death-matthew-esmond-white-carlow/reference.md) and [asylum minutes](../sources/corpus/carlow-lunatic-asylum-dr-white-1836-1866/reference.md).

## Open gaps

1. **Matthew's father: answered** 30 December 2026. [Burke's Landed Gentry, 1850](../sources/corpus/1850-burke-landed-gentry-white-of-scarnagh/reference.md) names him as eldest son of Lawrence Esmonde White of Scarnagh and Jane Plunkett, and Lawrence as only son of Matthew White and Mary Esmonde. The marriage date and two children's birth dates agree with the registers. The Trinity admission entry is now only a cross-check. Still open: Lawrence's death (February 1844 or 1845), and original records for the Whites before 1773, the Plunketts of Portmarnock and the Byrnes of Killoughter.
2. **"Ballynallench": answered.** It is Ballynahinch, near Killoughter; Foster's *Peerage* of 1882 calls Matthew "of Scarnagh and Ballynahinch".
3. **Shea and Buckley marriage, 1841: answered** 31 December 2026. It is in the Kilmichael register ([Shea and Buckley entries](../sources/corpus/shea-buckley-inchigeela-1824-1893/reference.md)).
4. **Esmonde line:** added 30 December 2026 from Mary Esmonde back to Walter Esmonde of Johnstown, from [published pedigrees](../sources/corpus/esmonde-of-ballynastragh-pedigrees/reference.md). Wanted: an original record for any link, first the 1767 administration of James Esmonde and the 1645 funeral certificate of Lord Esmonde. Lord Esmonde's parents are disputed. The FitzGeralds of Dromana are not yet traced.

# Irish registers — Matthew White × Catherine Byrne (Carlow line)

Working memo (29 December 2026). Fold stable conclusions into `people/*.md` and corpus `reference.md`.

## Targets

| Need | Why |
|------|-----|
| Marriage Matthew/Mathew White and Catherine Byrne | Before September 1837 (first child baptism); may name her parents' parish |
| Carlow RC baptism images for William (1843) and siblings | Confirm Frederick/Frances five-month gap; primary wording for parents |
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

Image tiles use `iserver.nli.ie/.../iipsrv.fcgi` and reject direct off-site download. **`nli_registers.py capture`** (29 Dec 2026 pass 2): **10 s** inter-page pace, block/CAPTCHA handling, tall viewport, zoom-to-fit on `.BRscreen`, optional scroll-stitch only when a BookReader scroller is found, register crop (or chrome-stripping fallback). **Do not file** or transcribe until CLI shows `imgH` ≤ `viewH` (no “still taller than viewer” warning) and the target entry is visible in the PNG.

### Harvest (29 December 2026)

| Item | Result |
|------|--------|
| William baptism, 29 Sep 1843 | Folio **83**, `vtls000634426`: captured only down to about 24 September; entry not yet read |
| Marriage 1835–1837 folios (filter pages 29–34) | PNGs in [1843-baptism-william-white-carlow](../sources/corpus/1843-baptism-william-white-carlow/). Captures show the upper part of each page only, so none of these folios is fully searched |
| OCR scan marriages | No Tesseract hits; vision read required |

**Iveleary (Shea)** — parish **0062**, baptisms **04795/02** `vtls000634160`. Cornelius Shea 19 Sep 1856: entry below the edge of the folio **54** capture; see [1856-baptism-cornelius-shea-iveleary](../sources/corpus/1856-baptism-cornelius-shea-iveleary/).

## FamilySearch CLI spot-check

Narrow marriage query (Matthew White, spouse Byrne, Carlow, 1833 ±2) returned hundreds of unrelated hits; facet did not isolate an Ireland RC marriage row. Index-only use remains sufficient until a browser UI search with marriage record-type filter is run on profile `familysearch`.

## Open gaps

1. **William White baptism (29 Sep 1843)** — recapture folio 83 with fixed `capture` (whole spread); transcribe only from the PNG.
2. **Marriage White × Byrne** — recapture and read Carlow **04193/05** folios (1835–1837 and earlier tail); prior captures were truncated at the viewport top.
3. **Cornelius Shea baptism (19 Sep 1856)** — recapture Iveleary **04795/02** folio **54** foot (entry below prior crop).
4. **Wicklow Byrne** — NLI parish browse when a parish hypothesis exists (direct-ancestor marriage only).
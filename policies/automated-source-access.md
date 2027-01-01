---
slug: automated-source-access
status: approved
---

# Automated source access

Research is automated, using routes the source permits.

## Every source

- Stop at the first refusal (HTTP 429, a block page, or a terms notice); FamilySearch 429s follow the [cool-down](#familysearch). Read the whole message before any further request.
- **Cloudflare / CAPTCHA on archive sites:** use browser-fleet with [`scripts/fleet_challenges.py`](../scripts/fleet_challenges.py)—wait for interstitials, then **CapSolver** (Turnstile via API; reCAPTCHA v2 via `fleet_solve_captcha`). Keys: `CAPSOLVER_API_KEY` or `BROWSER_FLEET_CAPSOLVER_API_KEY`. Prefer **named Chrome profiles per host** so a one-time clearance persists. Stop on a hard block with no widget to solve.
- **A browser check goes to Script Builder**, which works out an automated step: see [browser-checks.md](browser-checks.md). This applies to every site below.
- An item that can only be viewed on site is not a refusal: see [Items held on site](#items-held-on-site).
- Do not get round a refusal by changing tool, browser, session, account or request pacing.
- Space requests across separate runs as well as within one. A pause inside one script run does not cover a loop that restarts the script.
- No wildcard sweeps and no "all pages" on large result sets. Narrow the query first.
- Prefer official APIs and bulk downloads.
- Then follow [no-manual-handoff.md](no-manual-handoff.md).

## Items held on site

Some items can only be viewed in a particular place, such as a FamilySearch Centre or affiliate library, or an archive reading room. When a source says this about one item:

- Do not request it again, and do not try another route to the same image.
- Add it to [`sources/acquisition/queue.yaml`](../sources/acquisition/queue.yaml) with the record ID, image reference and where it can be viewed.
- Note it under **Open gaps** in the source bundle.
- Carry on with the rest of the work.

This covers a restriction on a named item only. A 403 that comes with no such restriction, or that also hits searches and other records, is a refusal.

## FamilySearch

The user paused FamilySearch on 30 December 2026 and allowed it again on 31 December 2026, within the limits below.

On 28 December 2026 FamilySearch answered record searches with HTTP 429:

> Any programmatic access, reformatting, or rerouting of this data without permission is prohibited.

Later that day the user confirmed that the vault may use FamilySearch, provided requests are paced carefully. Use it within these limits:

- One request at a time, with at least **15 seconds** between requests, counted across separate runs and tools.
- Look up named people with a place or date. No wildcards, no name loops, no paging through large result sets, no whole films.
- Try an open source that holds the same record first (for Vaud parish registers, DAVEL).
- On HTTP 429, pause FamilySearch for at least **10 minutes**, then carry on at the pace above, one request at a time. Say so in the next report. If the first request after the pause is refused too, stop FamilySearch use and tell the user. `scripts/fs_search.py` records the 429 and refuses to run until the 10 minutes have passed.
- On a block page, terms notice or unexplained 403, stop all FamilySearch access, tell the user, and wait for their answer.
- A Centre-only or affiliate-only image goes to the acquisition list and work carries on ([Items held on site](#items-held-on-site)).

The harvest steps in [familysearch-session-harvest.md](familysearch-session-harvest.md) apply within these limits.

## RGIA (Russian State Historical Archive)

`fgurgia.ru`, the public catalogue of file titles. `robots.txt` allows it (1 January 2027). Use `scripts/rgia_search.py`, 10 s apart, no login. The files themselves are not online.

## Thurgau (Staatsarchiv)

`archivportal.tg.ch` puts a browser check in front of its pages. The user asked for it to be used with the vault browser; `scripts/thurgau.py` does so. Its `robots.txt` (29 December 2026) allows Claude agents search and record pages, and disallows export, PDF, preview and hierarchy pages. Open only `/search` and `/records/ID`, at least **5 seconds** apart.

## DAVEL (Archives cantonales vaudoises)

`davel-vd.ch` puts a JavaScript browser check in front of its pages. The user approved passing it with the vault browser. `scripts/davel.py harvest` stores the cookie that the check sets, and `scripts/davel.py get` reuses it.

- One request at a time, at least **10 seconds** apart.
- Fetch the registers the research needs, not whole series.
- Keep downloaded volumes in `~/.cache/family_tree/davel/` (they run to hundreds of megabytes). File the cited pages in `media/docs/`.
- On a CAPTCHA, 429 or block page, stop and tell the user.

## National Library of Ireland (Catholic parish registers)

`registers.nli.ie` disallows Claude user agents in `robots.txt` and answers plain requests with 403. On 29 December 2026 the user asked for the registers to be read with the vault browser; `scripts/nli_registers.py` does so. This approval covers that site only.

- Open the parishes and register pages that a named ancestor needs. No whole-volume or whole-parish harvests.
- One page at a time, at least **8–10 seconds** apart, counted across separate runs and threads (`nli_registers.py` uses 8 s unless raised).
- On a 429, block page or 403 in the browser, wait at least **10 minutes**, then try once. If that is refused, wait an hour and try once more. If still refused, stop NLI work for the day and say so in the report.
- On a CAPTCHA, do not solve it. Leave the page, add the item to the acquisition queue and carry on with other work.
- A captured image must show the whole entry before anything is transcribed from it. An index reading is never filed as a transcription of the register.

## National Archives of Ireland census (nationalarchives.ie)

1901 and 1911 household index and form images. **Free, no login.** `robots.txt` allows all agents (checked 31 December 2026). Search uses hash parameters on a SPA; `scripts/nai_census.py` with profile **`nai-census`**:

- `search` — `search-results/#census_year=…&surname__icontains=…` plus at least one place filter (`county`, `townland__icontains`, or `ded__icontains`); loads the site home between searches so the hash is re-read (~12 s for results).
- `record` — `census-record/#id=…&c20_year=…` (household members and links to forms).
- `image` — `view-pdf/?doc=nai…` via paced **curl** (one page PDF).
- Named ancestor lookups only. One search, record, or image per run, **10 s** apart. Stop on HTTP 403/429, block page, or CAPTCHA.

Distinct from **NLI Catholic registers** (`registers.nli.ie`, `nli_registers.py`).

## Noorlib (Noor Digital Library)

`noorlib.ir/robots.txt` disallows all automated agents other than named search engines. On 30 December 2026 the user asked for the pages of Hedayat's *Safarnāmeh* after p. 148 to be read with the vault browser. This approval covers that site only.

- Open only the pages a research question needs, at least **10 seconds** apart. No whole-book harvests.
- On a login demand, CAPTCHA, 429 or block page, stop Noorlib work and say so.

## Matricula (data.matricula-online.eu)

`robots.txt` excludes ClaudeBot and closes page views (`?pg=`) to automated agents. On 30 December 2026 the user approved reading one volume with the vault browser: Alzenau 00110 (Wasserlos baptisms), for the Knecht search. Later that day the user approved the Pflaumheim and Wenigumstadt baptisms (Pflaumheim 03855; Wenigumstadt is not online). `scripts/matricula.py` does so. Any other volume needs the user's approval first.

- Open only the pages the question needs, at least **10 seconds** apart. No whole-volume harvests.
- On a CAPTCHA, 429 or block page, stop Matricula work and say so.

## Dodis (Diplomatic Documents of Switzerland)

`dodis.ch` has a public search interface. On 30 December 2026 the user approved paced catalogue use; `scripts/dodis_search.py` reads the search SPA with the vault browser.

- Named people and topics only. No bulk export of the database.
- One search or document view per run, at least **10 seconds** apart.
- Stop on a block page or terms refusal.

## DIGAR (dea.digar.ee)

Estonian newspapers on a Veridian portal; Cloudflare blocks plain curl. On 30 December 2026 the user approved browser access; `scripts/digar_search.py` searches and fetches named issue PDFs using **profile `digar`**, shared `_veridian.py` (settle + result polling).

- Narrow queries and single-issue PDFs only.
- One page or PDF per run, at least **10 seconds** apart.
- Stop on CAPTCHA, 429, or block.

## e-newspaperarchives.ch (optional — often blocked)

Swiss national newspapers (Veridian, same stack as DIGAR). **Stricter Cloudflare managed challenge** than DIGAR: under browser-fleet the Turnstile widget usually does not mount, so automated runs lack **`cf_clearance`** on profile **`enewspaper`**. Treat the portal as **optional**: use [Le Temps](#le-temps-archives-letempsarchivesch), [Scriptorium](https://www.scriptorium.ch) (`scriptorium_search.py`), or other Swiss routes unless `enewspaper_search.py check` reports clearance.

CapSolver **`AntiCloudflareTask`** (proxy + API key) is **not** the default vault path. See [research/e-newspaper-cloudflare.md](../research/e-newspaper-cloudflare.md).

`scripts/enewspaper_search.py` — `check`, `warmup`, `search`, `pdf` when clearance exists.

- Same pacing limits as [DIGAR](#digar-deadigaree) when used. Stop if `check` shows no `cf_clearance`.

## HathiTrust (catalog.hathitrust.org)

Plain HTTP to the **catalog UI** returned **403** (Cloudflare **managed**) on **1 January 2027**. There is **no** public keyword-search API: use `scripts/hathitrust_search.py` **`search`** through browser-fleet profile **`hathitrust`** (Firebird SPA; allow time for results to render). Identifier lookups use the open **Bibliographic API** (`/api/volumes/brief|full/<type>/<id>.json`) and **`volumes`** subcommand. **`https://oai.hathitrust.org/`** OAI-PMH is open on curl (bulk harvest, not ad hoc name search). **10 s** pacing across runs.

## WorldCat (search.worldcat.org)

`curl` returns **200** but the hit list is client-rendered. `scripts/worldcat_search.py` uses profile **`worldcat`** and dismisses the first-visit **Terms and conditions** modal (click **I agree**, then **Continue**) before reading results. Optional **`title`** opens `/title/<id>`. **10 s** pacing.

**Library of Congress:** no vault script — use open SRU on `http://lx2.loc.gov:210/LCDB` (or `https://lx2.loc.gov/sru/lcdb`) with plain `curl` (e.g. `bath.personalName="Saginian"`). **10 s** between queries.

## NLA Armenian periodicals (tert.nla.am)

Plain `curl` returns Cloudflare **403** (same as haygirk). `scripts/nla_tert.py` uses profile **`nla-haygirk`** (`check`, `search`, `record`, `archive`, `pdf`). Koha OPAC on **1 January 2027** did not list «Րաֆֆի տարեգիրք» (Tehran 1969–1971); scan paths may live only under **`/archive/…`** (direct paths return Koha **403** until located). **10 s** pacing.

## University of Michigan (search.lib.umich.edu)

Plain `curl` returned **403** on **1 January 2027**; `scripts/umich_search.py` (`search`) uses profile **`umich`**. Automation may still refuse if Cloudflare does not clear; report and stop per [browser-checks.md](browser-checks.md). **10 s** pacing.

## Glendale Library (glac.bibliocommons.com)

Plain `curl` to search URLs returned **202** with no catalogue rows on **1 January 2027**; use `scripts/glac_search.py` **`search`** on profile **`glac`**. **10 s** pacing.

## Qatar Digital Library (qdl.qa)

British Library Qatar partnership catalogue; Cloudflare on anonymous HTTP (`cf-mitigated: challenge`; archive, IIIF manifest and PDF URLs return **403** to plain `curl`). On **1 January 2027** Script Builder extended `scripts/qdl_search.py` per [browser-checks.md](browser-checks.md), profile **`qdl`**:

- `check` — `curl` vs browser on a sample archive record.
- `search`, `archive` — catalogue (unchanged); each navigation runs `retry_after_browser_check()` (`settle_page` + reload).
- `pages` — one record’s IIIF manifest (`/en/iiif/…/manifest`) and saves delivery JPEGs (`full/!1200,1200/0/default.jpg`), **10 s** between images.
- `pdf` — follows the record’s **Download PDF** link through the browser session; prints whether plain `curl` got **403** vs a session fetch.
- Stop on hard block after retries. A **403 on PDF without a cleared session** is the Cloudflare check, not proof the file is withheld; distinguish with `pdf` + `check`.
- Cited records only (e.g. Macdonald journals IOR/L/PS/9/71/108, /261 for Saginian / Tabriz 1827 research).

## Gallica (BnF)

`gallica.bnf.fr` blocks anonymous programmatic SRU and often shows a Cloudflare hard block without a widget. On 30 December 2026 the user approved search via the vault browser; `scripts/gallica_search.py` uses **profile `gallica`** (clearance cookies persist per profile), **`navigate(..., settle=True)`** via `fleet_challenges.py`, and the home-page `motcle` form (sync evaluate—not async). Optional `--sru` hits the SRU endpoint through the same browser when needed.

- Named search strings and individual ARK records. No mass harvesting.
- One action per run, at least **10 seconds** apart. Stop on a hard block that settle cannot clear.

## Bonn ULB digital collections

`digitale-sammlungen.ulb.uni-bonn.de` serves a browser verification interstitial. On 30 December 2026 the user approved paced search; `scripts/bonn_ulb.py` with **profile `bonn-ulb`**.

- `search` — `/search/quick?query=…` (links contain `titleinfo`).
- `periodicals` — Persian-orient periodical titles at `/topic/titles/3080607` (page 2: `?offset=21`).
- One action per run, at least **10 seconds** apart.
- On 30 December 2026 the user asked for *Habl al-Matin* to be read for Stump’s advertisements. Page images of a named newspaper may be fetched one at a time, at least **10 seconds** apart (the `robots.txt` crawl delay for Claude), starting with the pages most likely to carry what is sought.
- The same day the user asked for *Majles* (title 7272883) to be read for his advertisements, on the same terms.
- Later that day the user approved the same reading of *Tarbiyat*, *Sur-e Esrafil* and *Ruh al-Qodos* (`scripts/bonn_ulb.py issues`, then `read`).

## Swiss Federal Archives (BAR)

`www.recherche.bar.admin.ch` (load `/recherche/` first; no `#/` hash on first navigate). `robots.txt` disallows generic agents; on 30 December 2026 the user approved search through the vault browser like NLI. `scripts/bar_search.py` with **profile `bar`**.

- `search` — `#searchFieldInput` and `button.btn-search`.
- `unit` — hash navigation to `#/en/archive/unit/<id>`.
- Named queries only. One action per run, at least **10 seconds** apart.

## Estonian National Archives AIS (ais.ra.ee)

`robots.txt` disallows generic agents; on 30 December 2026 the user approved catalogue GET and browser follow-up like NLI. `scripts/ais_ra_search.py` uses paced HTTP for description-unit and family-register search.

- Use `title=` / `refcode=` parameters; avoid wildcard substring sweeps on `query=`.
- One request per run, at least **10 seconds** apart.

## Le Temps archives (letempsarchives.ch)

On 30 December 2026 the user approved browser search; `scripts/letemps_search.py` (profile **`letemps`**).

- `search` — `/recherche?q=…`
- `harvest` — article URL → IIIF page JPEG (session `fetch`; not plain `curl`).
- Named queries and date windows. One search or harvest per run, at least **10 seconds** apart.

## DAZD (State Archive in Zadar)

`dazd.hr` and `vodic.dazd.hr` allow paced automated visits to inventories the research names. On 30 December 2026 the user approved `scripts/dazd_search.py` for register-book tables, fond inventories, and pregled viewers.

- Direct-ancestor or named-family volumes only.
- One HTTP or browser action per run, at least **10 seconds** apart.

## DIKAZ (dikaz.zkzd.hr)

Digital library of the Research Library of Zadar: Zara almanacs and newspapers. Its `robots.txt` closes the page viewer to automated tools. On **31 December 2026** the user approved the almanacs of 1811, 1812, 1813, 1815 and 1816 and the *Gazzetta di Zara* for the weeks after 28 January 1839. Those have been read; any other item needs a new approval. `scripts/dikaz.py`:

- `info` — title and page count; `page` — named pages of an approved item.
- **10 s** apart. Stop at the first refusal.
- The site's own text search returns an error, so no result there means nothing.

## ARHiNET / HAIS (Croatian catalogues)

`arhinet.arhiv.hr` and `hais.arhiv.hr` are used for DAZD fond references. On 30 December 2026 the user approved browser catalogue reads; `scripts/arhinet_search.py`.

- Named ItemId lookups and narrow search strings. One action per run, at least **10 seconds** apart.
- If DNS or connection fails, stop and note it; do not loop alternate hosts in one run.

## Zürich State Archives (suche.staatsarchiv.djiktzh.ch)

ASP.NET WebForms UI (`ctl00_cntMainArea_txtVolltext` / `btVolltextSuche`, with label-based fallbacks for EN/FR/IT). On 30 December 2026 the user approved browser search; `scripts/zurich_archives.py` with **profile `zurich-archives`**, `navigate` + **`settle_page`**, and result polling on `detail.aspx` links.

- `search` — `volltextsuche.aspx`; `detail` — `detail.aspx?ID=…`.
- Named surname or record-id lookups. One action per run, at least **10 seconds** apart.

## BBLD (bbld.de)

Baltic biographies (GND person pages). Plain TLS/curl from the research host has failed. On 30 December 2026 the user approved browser access; `scripts/bbld_search.py` with **profile `bbld`** and **`read(..., settle=True)`** on each GND URL.

- Open named GND records only. One page per run, at least **10 seconds** apart.
- Stop on HTTP errors or refusals from the host.

## CASCAT (Cumbria Archives)

`archiveweb.cumbria.gov.uk` (CalmView). `robots.txt` disallows all automated agents (including ClaudeBot). The public site at `cumbriaarchives.org.uk` asks crawlers for a **6 s** delay. On 30 December 2026 the user asked for Kendal/Westmorland catalogue reads (Quaker books, deeds, wills, parish-related holdings) through the vault browser; `scripts/cascat.py` with **profile `cascat`**.

- `search` — `Overview.aspx?q=…&src=CalmView.Catalog` (title and description fields only).
- `record` — `Record.aspx?src=CalmView.Catalog&id=…` (archive reference; slashes encoded as `%2f`).
- Named queries and references only. One search or record per run, at least **10 seconds** apart.
- Read [Terms of use](https://archiveweb.cumbria.gov.uk/CalmView/Aboutcatalogue.aspx) before searching. On a block page, CAPTCHA, HTTP 403/429, or CalmView’s “problem searching the database” maintenance message, stop and report it; do not work around it.
- Legacy piece numbers on The National Archives copy of this catalogue (e.g. `WDFCF 1/12`) may not match current CASCAT hierarchy after re-cataloguing; use `search` or browse via `TreeBrowse.aspx` when a direct `record` says the entry does not exist.
- Prefer `scripts/tna_search.py` for older Discovery snapshots; use CASCAT when fuller or newer descriptions are needed.

## FreeREG (freereg.org.uk)

Free UK Genealogy parish register index (baptisms, marriages, burials). `robots.txt` (30 December 2026) lists disallow rules only under **Mediapartners-Google** and **AmazonAdBot** for `/search_queries` and `/search_records`; there is no rule block for other agents and no crawl delay. Site [terms](https://www.freereg.org.uk) treat the service as a **finding aid** and say extracted register data must not be reproduced. On 30 December 2026 the user approved named searches through the vault browser; `scripts/freereg_search.py` with **profile `freereg`**.

- `search` — `/search_queries/new` (reject the cookie banner first), then the result page `/search_queries/<id>`.
- Named ancestor lookups only (surname, optional forename, year span, up to three Chapman county codes). One search per run, at least **10 seconds** apart.
- File only hit counts and short index lines needed for genealogy notes, not bulk transcript dumps.
- On a block page, CAPTCHA, or HTTP 403/429, stop and report it.
- Do not combine **`--occupation`** with **`--nearby`** in one run (browser-fleet times out).

## Foundation for Medieval Genealogy — Medieval Lands (fmg.ac)

*Medieval Lands* (Charles Cawley) is the main open prosopography on **fmg.ac**. Plain `curl` often receives **HTTP 406 Not Acceptable** (LiteSpeed / ModSecurity behind Cloudflare); browser-fleet on profile **`fmg`** has reached `CONTENTS.htm` and chapter pages. On 30 December 2026 the user approved named chapter reads through the vault browser; `scripts/fmg_search.py`.

- `contents` — chapter list from `CONTENTS.htm`.
- `chapter` / `find` — one `.htm` file per run; `find` returns short in-page context only.
- At least **10 seconds** apart. Do not mirror whole chapters; cite sparingly in vault notes.
- Stop on 406, 404, or other block pages.

## medievalgenealogy.org.uk

Chris Phillips's **medieval English genealogy** site (feet of fines abstracts, families, guides). Site search uses **FreeFind**; plain `curl` to the search endpoint is not reliable. On 30 December 2026 the user approved named searches through browser-fleet; `scripts/medievalgenealogy_search.py` with profile **`medievalgenealogy`**.

- `search` — FreeFind form on `search.shtml` (one query per run).
- `page` — read one on-site path (e.g. a fines abstract).
- At least **10 seconds** apart. Short excerpts for finding aids only.
- Stop on 406, block pages, or FreeFind errors.

## British Newspaper Archive (britishnewspaperarchive.com)

Bl/DC Thomson partnership with the British Library; strong coverage of **London local papers** (Paddington Times, Kilburn Times, Islington Gazette, etc.). **Paid subscription** is required for **page images** in the image viewer; the **search results index** (snippet + metadata + `image-viewer` links) has often worked without login when the security interstitial is clear. Plain `curl` usually receives a Cloudflare **security check** HTML page; browser-fleet on profile **`bna`** sometimes passes it (intermittent — re-run `check` if searches fail). CapSolver + residential proxy is **not** the default vault path.

On 30 December 2026 the user asked for named catalogue-style reads through the vault browser; `scripts/bna_search.py` with **profile `bna`**.

- `check` — report `cf_clearance` and whether the security interstitial is active.
- `search` — `/search-newspapers/results` with `keywords`, optional `startdate` / `enddate`, `page`, `names`; `--newspaper` / `--place` use the filter drawer inputs `#publication-title` and `#publication-place` (URL `publication=` is ignored). Publication **autocomplete often does not run under CDP**; when it does not stick, `--newspaper` keeps only hits on the current page whose text matches the title (warning on stderr). Named ancestor queries only; one search per run.
- `viewer` — `/image-viewer?issue=BL/…` (subscription paywall common on the image itself).
- At least **10 seconds** apart across runs (`fleet_browser.Browser` holds a per-profile **flock** so concurrent scripts on the same profile queue instead of invalidating each other's lease). Short index lines for vault notes only; do not bulk-copy article text.
- On security check, block page, HTTP 403/429, or subscription login wall on the viewer, stop and report it; do not work around refusals.
- Many titles are mirrored on **Findmypast** (`search-newspapers`); that host also refuses unauthenticated automated requests — queue items stay on [`sources/acquisition/queue.yaml`](../sources/acquisition/queue.yaml) until a permitted route exists.

## GRO birth index (gro.gov.uk)

The official **GRO online index** (births 1837–1934 with **mother's maiden name**) requires a **free GRO account**; unauthenticated access redirects to login. GRO [terms](https://www.gro.gov.uk/gro/content/certificates/terms_conditions.asp) forbid **automated** searching. **`scripts/gro_search.py`** provides **`check`** only (login gate diagnostic); **`search`** prints why the index is not scripted and exits — use the GRO website manually and file district/volume/page in the corpus.

## Deceased Online (deceasedonline.com)

UK burial and cremation index; name search is free but **viewing hit lists requires a free registered account** (unauthenticated searches redirect to login with a count teaser only). Terms condition 12 forbids robots and extraction tools — named lookups only. On 30 December 2026 the user approved a vault script with optional login: `scripts/deceasedonline_search.py`, profile **`deceasedonline`**, optional `.env` `DECEASEDONLINE_USERNAME` / `DECEASEDONLINE_PASSWORD`. One search per run, **10 s** apart. Do not purchase or bulk-download register images through automation.

## Find a Grave (findagrave.com)

Memorial name search. `robots.txt` sets `Content-Signal: search=yes` for generic user agents (AI bots such as ClaudeBot are disallowed). Plain HTTP often gets **403**; use browser-fleet profile **`findagrave`**. No login for search summaries. `scripts/findagrave_search.py`: `check`, `search` (`--last-name`, `--first-name`, optional `--country`, year filters, `--page`). **10 s** apart. Short lines for vault notes; do not scrape bios or photos at scale.

## BillionGraves (billiongraves.com)

GPS headstone index; Cloudflare often blocks `curl`. On 30 December 2026 the user approved browser-fleet search: `scripts/billiongraves_search.py`, profile **`billiongraves`**. `check`, `search` by family/given name. **10 s** apart. Finding aid only.

## ARAR / Pan-Armenian Digital Library (arar.sci.am)

dLibra host for Armenian journals and books (NAS RA). `robots.txt` disallows `/dlibra/results`, `/dlibra/metadatasearch`, `/dlibra/indexsearch`, and `/Content/*/download`; direct `/Content/<id>/<file>.pdf` URLs have worked for cited folios. On **30 December 2026** the user sent this site to Script Builder despite those rules (Saginian / Tabriz / Maralan research). `scripts/arar_search.py` with profile **`arar`** (browser check under load):

- `search` — `dlibra/results` simple search (`SimpleSearchAction`, one page per run).
- `record` — `dlibra/docmetadata?id=…`.
- `pdf` — paced download of `/Content/<id>/<filename>.pdf` for corpus intake only.
- **10 s** apart. Stop on login demand, 409 session errors, or browser-verification failure after settle.
- **Browser check (1 Jan 2027):** intermittent “Verifying Browser” / high-load pages — `retry_after_browser_check()` in `search` / `record` re-runs `fleet_challenges.settle_page` and reloads the URL (up to three times) per [browser-checks.md](browser-checks.md). `record` lists `/Content/…/*.pdf` from content-page anchors as well as the embedded viewer.

## Bodiam Mill (www.bodiam-mill.net)

Kent local-history site (Sandhurst / Bodiam Road / Cherry Tree Cottage project): 1826 Gibson survey (`/ProGen/Land/TM1.htm`), auction lots, deeds, hearth tax. Plain `curl` always gets an **aMember** interstitial (*One moment, please…* / *being verified*). On **1 January 2027** Script Builder added `scripts/bodiam_mill.py`, profile **`bodiam-mill`**, **10 s** (or slower) pacing:

- `check` — contrast `curl` vs browser on `TM1.htm`.
- `page` — one path or URL (`/ProGen/Land/TM1.htm`, lot pages, `Auction Map.htm`, `hearth_tax.htm`, `deeds_intro.html`).
- `batch` — the standard ProGen list from the browser-check brief.
- **Browser check:** `Page.addScriptToEvaluateOnNewDocument` sets non-zero `outerWidth`/`outerHeight` (fleet CDP often reports `0×0`, which fails the site’s `zeroOuterDimensions` probe). Then `wait_through_verification()` until the title leaves the interstitial (up to 120 s). Stop on hard *access denied* text, not on the interstitial alone.
- **CDP helper:** `scripts/cdp_page_init.py` (browser-fleet venv); `fleet_browser.Browser.add_init_script()` falls back to it until the fleet hub exposes `fleet_add_init_script`. Acquire uses `cdp_background_window=false`.

**Kent OPC** (`kent-opc.org/Parishes/Tax/SandhurstHearth.html`): same interstitial class on a single `curl` probe (1 Jan 2027); no vault script yet — treat like bodiam-mill if hearth index is needed in browser.

## NLA full-text search (search.nla.am)

`scripts/nla_search.py` uses the site's own search and text export through profile **`nla-haygirk`**, 10 s apart. Whole-issue PDFs often answer **503**: stop at the first and try again in a later session.

## NLA Haygirk (haygirk.nla.am)

National Library of Armenia **Հայ Գիրք** Koha catalogue; many entries link **`/upload/…/*.pdf`**. Plain `curl` (including `robots.txt`) is **403** behind Cloudflare. On **1 January 2027** the user sent this target to Script Builder per [browser-checks.md](browser-checks.md). `scripts/nla_haygirk.py` with profile **`nla-haygirk`**:

- `search` — `opac-search.pl` (optional `--idx title` / `author`).
- `record` — `opac-detail.pl?biblionumber=…` (metadata + PDF / image-viewer URLs).
- `pdf` — download an `upload/` PDF through the browser session (`fetch` with cookies).
- **10 s** apart. `settle_page` after each navigation; stop on hard block or CAPTCHA after retries.

Saginian / Catholicos Yeprem context: [akak-catholicos-yeprem-georgian-fugitives](../sources/corpus/akak-catholicos-yeprem-georgian-fugitives/reference.md).

## NPLG Iverieli DSpace (dspace.nplg.gov.ge)

Georgian parliamentary library digital repository. `robots.txt` disallows `/simple-search`, `/discover`, and search query parameters. A plain GET to `/simple-search` is answered **410 Gone**; the vault script adds **`envfv`** from the site’s own homepage meta (`sourcefv`, currently `ex20261101`). User approved scripted **search** with that token **31 December 2026** (after the 410/envfv explanation; Georgian / Saginashvili line). `scripts/nplg_search.py`:

- `search` — `simple-search?query=…&envfv=…` (named ancestor lookups only; one page per run).
- `item` — `/handle/1234/…` metadata page.
- `download` — `/bitstream/…` PDF path or URL.
- **10 s** apart. Stop on HTTP 410, 403, 429, login, or CAPTCHA. If `envfv` stops working, **do not** probe alternate search routes.

## IranDoc Ganj (ganj.irandoc.ac.ir)

Iranian theses database. **Often unreachable** from outside Iran (TCP timeout); `robots.txt` unknown when down. User approved target **30 December 2026** (Ahmadi thesis, East Azerbaijan churches). `scripts/irandoc_search.py`:

- `check` — TCP/HTTP probe only; exit 2 when unreachable (do not loop).
- `search` / `record` — profile **`irandoc`** when `check` passes.
- **10 s** apart. Stop on CAPTCHA, login requirement, or block.

## Hungaricana (library.hungaricana.hu)

Hungarian national library portal (Austro-Hungarian **Schematismus** / army lists, newspapers). Plain HTTP often returns **403**; browser-fleet profile **`hungaricana`** reaches search and viewers. On **31 December 2026** the user asked for vault access despite the curl refusal; `scripts/hungaricana_search.py`:

- `search` — `/search/results/?list=` (base64 JSON query).
- `view` — `/view/<collection>/` with optional `--pg` and highlight `--query`.
- Named lookups only. **One command per run**, at least **10 seconds** apart (script `PAUSE`). Prefer **`view <collection>`** with a known volume id over repeated **`search`** when avoiding rate limits.
- Stop on **403** in the browser, login wall, or block page; **do not chain a second search** in the same session after a 403 — stop Hungaricana for the day and use alternate list routes in [research/addobbati/ir46-sarajevo-1878-and-alternate-lists.md](../research/addobbati/ir46-sarajevo-1878-and-alternate-lists.md) (Internet Archive, Gallica, MEK, direct viewer URLs).
- Existing exports under `media/docs/hungaricana-schematismus/` remain valid; re-verify page images against the viewer when ingesting new years.

## Dalmazia EU (dalmaziaeu.it)

Fondazione Rustia Traine site (Dalmatian dictionary, *Il Dalmata*, PDFs). Plain **`curl` is HTTP 403** (Cloudflare). `scripts/dalmaziaeu_search.py` with profile **`dalmaziaeu`**:

- `check` — reports live site vs Cloudflare block (some hosts get a hard *Sorry, you have been blocked* with no widget).
- `page` — one path per run when `check` is `ok`.
- **10 s** apart. Do not rotate proxies or hammer the host.
- Biographical dictionary text for Addobbati research is already in [garbin-devidovich-2012-dalmazia-nazione](../sources/corpus/garbin-devidovich-2012-dalmazia-nazione/); use that mirror when `check` fails.

## FreeCEN (freecen.org.uk)

Free UK census index (1841–1911). Same `robots.txt` pattern as FreeREG (disallow under Mediapartners-Google / AmazonAdBot only). On 30 December 2026 the user approved named searches through the vault browser; `scripts/freecen_search.py` with **profile `freecen`**.

- `search` — `/search_queries/new` (reject the cookie banner first); selecting a county triggers the place list in `#search_query_freecen2_place_ids`.
- `record` — `/search_records/<id>/…` household page (relationship, age, occupation, birthplace, piece/folio/page).
- Named ancestor lookups only. One search or record per run, at least **10 seconds** apart. Short index lines for vault notes only.
- Coverage is patchy; the script prints a coverage warning on zero hits.
- On a block page, CAPTCHA, or HTTP 403/429, stop and report it.

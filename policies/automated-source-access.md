---
slug: automated-source-access
status: approved
---

# Automated source access

Research is automated, using routes the source permits.

## Every source

- Stop at the first refusal (HTTP 429, a block page, or a terms notice); FamilySearch 429s follow the [cool-down](#familysearch). Read the whole message before any further request.
- **Cloudflare / CAPTCHA on archive sites:** use browser-fleet with [`scripts/fleet_challenges.py`](../scripts/fleet_challenges.py)—wait for interstitials, then **CapSolver** (Turnstile via API; reCAPTCHA v2 via `fleet_solve_captcha`). Keys: `CAPSOLVER_API_KEY` or `BROWSER_FLEET_CAPSOLVER_API_KEY`. Prefer **named Chrome profiles per host** so a one-time clearance persists. Stop on a hard block with no widget to solve.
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

## Noorlib (Noor Digital Library)

`noorlib.ir/robots.txt` disallows all automated agents other than named search engines. On 30 December 2026 the user asked for the pages of Hedayat's *Safarnāmeh* after p. 148 to be read with the vault browser. This approval covers that site only.

- Open only the pages a research question needs, at least **10 seconds** apart. No whole-book harvests.
- On a login demand, CAPTCHA, 429 or block page, stop Noorlib work and say so.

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

## Qatar Digital Library (qdl.qa)

British Library Qatar partnership catalogue; Cloudflare on anonymous HTTP. On 30 December 2026 the user approved browser access; `scripts/qdl_search.py`.

- Catalogue search and named archive pages only. Download only images the viewer exposes for a cited record.
- One action per run, at least **10 seconds** apart.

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

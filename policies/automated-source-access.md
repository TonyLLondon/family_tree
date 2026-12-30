---
slug: automated-source-access
status: approved
---

# Automated source access

Research is automated, using routes the source permits.

## Every source

- Stop at the first refusal (HTTP 429, a block page, or a terms notice); FamilySearch 429s follow the [cool-down](#familysearch). Read the whole message before any further request.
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


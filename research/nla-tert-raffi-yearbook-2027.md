# tert.nla.am — «Րաֆֆի տարեգիրք» scout (1 Jan 2027)

**Target:** yearbook «Րաֆֆի տարեգիրք», Tehran, Modern press, **1969 / 1970 / 1971**, ed. Tachat Poghosian. Needed: **1970** p. 657 (Zora Saginian); **1969** pp. 345–416 (Mamian, Armenian diocese of Atrpatakan).

## Script

`scripts/nla_tert.py` — profile **`nla-haygirk`**, Cloudflare settle + `fleet_browser_retry` (fresh tab). `check` OK on `https://tert.nla.am/`.

## Koha OPAC (tert)

| Query | idx | Result |
|-------|-----|--------|
| «Րաֆֆի տարեգիրք» | (default) | **No results** |
| Րաֆֆի | ti | **No results** |
| Raffi | ti | **No results** |
| Poghosian | au | **No results** |
| տարեգիրք | ti | other yearbooks (not Raffi) |
| Տաճատ | au | many periodicals (not Raffi yearbook) |

**Conclusion:** the Raffi annual is **not** in the union continuing-resources OPAC as of 1 Jan 2027. Haygirk timed out on the same query in one run; may still be worth a second pass on haygirk.

## `/archive/`

- `https://tert.nla.am/archive/` via in-page `fetch` → **HTTP 403** Koha error page (not a directory listing).
- Known scan URLs likely need paths from librarians, citations, or another index.

## Follow-on searches

- NLA unified search / digilib link from tert home (if separate index lists serial scans).
- Citation on Zora Saginian article for explicit `archive/…` PDF URL.
- `nla_tert.py pdf` once a direct `.pdf` URL is known (chunked download like haygirk).

## Update

The "separate index" exists: [search.nla.am](https://search.nla.am/), full text of about 800,000 scanned issues, read with `scripts/nla_search.py`. It does not hold the Raffi yearbook, but *Hask*, 1972, no. 5–6, p. 36, reviews the 1970 volume.

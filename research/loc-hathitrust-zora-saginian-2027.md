# Library catalogues — Zora Saginian novels (1 Jan 2027)

**Author:** Zohrab "Zora" Saginian (1883–1970), David Khan's great-grandson.

| Novel | Imprint | NLA Haygirk |
|-------|---------|-------------|
| *Հանդիսատեսները* (*The Spectators*) | Los Angeles, 1994, 319 pp. | [37843](https://haygirk.nla.am/cgi-bin/koha/opac-detail.pl?biblionumber=37843) (no scan) |
| *Մեր Թաւրիզը* (*Our Tabriz*) | Los Angeles, **1997** (AbeBooks once: *Mer Tavriz-e*, **Saginian Jora**, 511 pp., **1995**) | not catalogued on Haygirk (1 Jan 2027) |

## Library of Congress (no script)

Open **SRU** on plain `curl` — e.g. `http://lx2.loc.gov:210/LCDB?version=1.1&operation=searchRetrieve&query=bath.personalName=%22Saginian%22&maximumRecords=20&recordSchema=mods`. **Four** Armen A. Saginian hits; **zero** for *Handisatesnere* / Saginean novelist imprints.

## HathiTrust

See `scripts/hathitrust_search.py`. Catalog UI behind Cloudflare; Bibliographic API is identifier-only. Keyword harvest still blocked on Firebird SPA in fleet automation.

## WorldCat (`scripts/worldcat_search.py`) — batch 1 Jan 2027

| Query | Results |
|-------|---------|
| **Saginean** | **7** (both novels + other Zōra works) |
| **Zōra Saginean** | **6** (both novels in top hits) |
| **Saginian** | **40** (mostly Armen A.) |
| **Zora Saginian** | **3** (other Zōra titles; not the two LA novels in top five) |
| **Saginian Jora**, **Jora Saginian**, **Mer Tavriz**, **Handisatesner** | no matches |
| **Mer Tawrize** | sparse shell (use **Saginean** or title ids) |
| **Handisatesnere** | often opens title page directly |

**Title ids:** [910338998](https://search.worldcat.org/title/910338998) (*Spectators*, 1994); [39153493](https://search.worldcat.org/title/39153493) (*Our Tabriz*).

**Holdings:** *Spectators* — **no libraries listed** on WorldCat UI; Glendale holds *Our Tabriz* in print (see below).

## Glendale Library (`scripts/glac_search.py`) — batch 1 Jan 2027

| Query | GLAC |
|-------|------|
| **Saginean**, **Saginian**, **Zora Saginian**, **Zōra Saginean**, **Mer Tawrize** | **Mer Tʻavrizě** (1997), Arm FIC SAGINEAN,ZOR |
| **Handisatesnere**, **Handisatesner**, **Saginian Jora**, **Mer Tavriz** | nothing |

**Scan:** neither WorldCat nor Glendale OPAC shows a digital scan; Haygirk still has no upload.

## Open gaps

- HathiTrust keyword pass when `hathitrust` profile + SPA scrape work.
- `hathitrust_search.py volumes oclc …` once a numeric OCLC is confirmed (WorldCat title id ≠ bib API oclc type — verify via record).
- LAPL / UCLA / LINK+ (Glendale UI points to LINK+ for misses).
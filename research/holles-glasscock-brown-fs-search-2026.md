# Holles, Glasscock and Brown: FamilySearch search log (29 December 2026)

> **Filter error, noted 31 December 2026.** The searches here that used `f.recordType=3` or `--record-type marriage` did not search marriages. Tests of the search service show 0 = birth, 1 = marriage, 2 = death, 3 = census. A result of 0 from them does not count as a negative; they need repeating with code 1.

Scope: direct ancestors I599 Sarah Ann Holles, I601 Sarah Glasscock, I227 William Brown and I228 Ann. Each FamilySearch request was made one at a time, at least 15 seconds apart, under [automated-source-access](../policies/automated-source-access.md). No 429, block page or terms notice was met.

## Found

| Person | Record | What it says | Bundle |
|--------|--------|--------------|--------|
| I227 / I228 | QPMH-H34Z (and N5BH-ZR7, same event) | Baptism, 11 Nov 1753, Luton. Lenord Brown; father Wm Brown; mother Ann. Image restricted. | [fs-qpmh-h34z-lenard-brown-baptism-luton-1753](../sources/corpus/fs-qpmh-h34z-lenard-brown-baptism-luton-1753/reference.md) |
| I601 | ZGX4-Y1PZ | Baptism, 4 Jan 1795, Middlesex. James Glasscock; father Jno Glasscock; mother Sarah. Image restricted. | [fs-zgx4-y1pz-james-glasscock-baptism-1795](../sources/corpus/fs-zgx4-y1pz-james-glasscock-baptism-1795/reference.md) |

Both images are restricted to FamilySearch Centres and affiliate libraries. Neither was retried. Both are on [`sources/acquisition/queue.yaml`](../sources/acquisition/queue.yaml).

## Not found

**I599 Sarah Ann Holles (1826 marriage to James Glasscock, St Dunstan Stepney).**

- `records --surname Glasscock --given James --spouse-surname Holles --record-type marriage --marriage-year 1826 --marriage-place Stepney`: returned US directories and census entries. No Holles or Stepney marriage.
- `records --surname Holles --given "Sarah Ann" --record-type marriage --marriage-year 1826 --marriage-place "Stepney, London"`: 63 results, none a marriage to a Glasscock.
- `records --surname Glasscock --spouse-surname Holles --spouse-given "Sarah Ann"`: 119,522 results. Spouse filter did not narrow the set.
- `records --surname Holles --spouse-surname Glasscock --record-type marriage`: 91,696 results, US census. No match.
- `records --surname Glasscock --given James --marriage-year 1826 --marriage-place "Stepney, Middlesex"`: 39 results. No 1826 marriage.

**I599 birth or christening (about 1809, Bethnal Green).**

- `records --surname Holles --given Sarah --birth-year 1809 --birth-place "Bethnal Green"`: 115 results. Nothing matched by name, date and place.

The CLI did not return a marriage for this couple. The browser fallback under [familysearch-session-harvest](../policies/familysearch-session-harvest.md#indexed-record-search-browser) applies only when the personas endpoint times out or returns 403, and it did not, so it was not used.

**I601 Sarah Glasscock as wife of John Glasscock.** The 1795 baptism above names her as mother. A separate marriage of John and Sarah before 1795 was not searched in this pass.

## Vault checks (no FamilySearch request)

- [james-glasscock-i598](../people/james-glasscock-i598.md) cites a baptism index reference R_948638923 for Stepney, 4 January 1795. That reference is not a FamilySearch record ID and has no corpus copy. It was not searched.
- The 1826 marriage appears in prose on [james-glasscock-i598](../people/james-glasscock-i598.md) with no corpus card.
- The Luton baptism search (surname Brown, given Lenard, Luton) also returned entries for the children of Lenard and Elizabeth. Ann Brown, baptised 4 December 1803 at Luton, with parents Lenard and Eliz Brown (QPCZ-M445), and William Brown, baptised 5 April 1801 (QPCZ-H7JK). Brittan (QPHX-WBMP, 1798) and Maria (QPWY-Q4KT, 1808) appear too. These name Lenard, not I227 or I228, so they are not evidence for those pages. They are recorded here for the Lenard and Ann Brown (I211) pages.

## Proposed next steps (agent tasks)

- **I599:** search for the St Dunstan Stepney 1826 marriage in the open registers that the vault already uses for London parishes, before any further FamilySearch request. Confirm the marriage through the James Glasscock page's cited sources.
- **I601:** look for a John Glasscock and Sarah marriage before 1795 at Stepney or Whitechapel, one request at a time.
- **I227 / I228:** search for a William Brown and Ann marriage at Luton about 1745–1753, to test the identification with the baptism.
- **Lenard Brown (I221):** file the Luton baptism index and the child baptisms as corpus cards, so the Lenard page can cite them.

## Second pass, 29 December 2026

- Searched the London and English marriage indexes (collections 1473014 and 3734475) for James Glasscock with Sarah Ann Holles or Hollis (1826), and with Ann Coupley (1822). No entry for either marriage.
- Found a second index entry for James's baptism, J3C9-VBC, naming St George in the East.

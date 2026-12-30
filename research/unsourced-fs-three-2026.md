# Unsourced direct ancestors: FamilySearch searches (29 December 2026)

Scope: three direct-ancestor pages with no source card or corpus bundle: [Sarah Ann Holles](../people/sarah-ann-holles-i599.md) (I599), [Rachel](../people/rachel-i662.md) (I662, wife of [Morgan](../people/morgan-i661.md) I661), and [Hans Rutishauser](../people/hans-rutishauser.md) (I169, husband of [Wybrata Rockenbass](../people/wybrata-rockenbass.md) I170).

FamilySearch was used under [automated-source-access](../policies/automated-source-access.md#familysearch): one request at a time, 20 seconds apart, named people with a place or date.

**Stopped on the fourth query.** FamilySearch returned HTTP 429 with a terms notice (data needs exceed the general-use licence; contact devsupport). The policy treats a terms notice as a stop, so no retry was made. FamilySearch access waits for the user's decision. Searches not run are listed below as not searched.

## Searches run

| # | Person | Query (CLI `records` unless noted) | Result |
|---|--------|------------------------------------|--------|
| 0 | — | `check` after token expiry; `fs_session_env --login --check` | Session restored (fleet login). No record data. |
| 1 | I599 Sarah Ann Holles | Surname Glasscock, given "Sarah Ann", birth 1809 ±3, Bethnal Green | 126 results. No Holles connection and no Bethnal Green 1809 christening for a Sarah Ann. Hits were other Glasscocks, plus a marriage of a Sarah Ann Glasscock to George William Church, which is not our couple. **Not found.** |
| 2 | I599 Sarah Ann Holles | Surname Holles, given "Sarah Ann", spouse Glasscock / James, birth 1809 ±4 | 3,155 results. Holes/Hole entries elsewhere in England, none at Bethnal Green or Stepney with a Glasscock spouse. **Not found.** |
| 3 | I599 Sarah Ann Holles | Surname Glascock (spelling variant), given James, spouse Holles, marriage 1826 ±2, Stepney, record type marriage | 11 results, all US directories or US census. **Not found.** |
| 4 | I662 Rachel | Given Rachel, spouse Morgan / Morgan, marriage 1770 ±2, Brecknock | **HTTP 429, terms notice.** Stopped. No result. |

Queries already run on 29 December, recorded in [holles-glasscock-brown-fs-search-2026](holles-glasscock-brown-fs-search-2026.md), were not repeated. Those were the 1826 marriage of Sarah Ann Holles to James Glasscock (Stepney), the Holles birth 1809 (Bethnal Green), and the Glasscock marriage search.

## Not searched (FamilySearch stopped)

**I662 Rachel (Llywel, Breconshire)**

- Marriage of Morgan and Rachel before 1776, in the Brecknockshire parish registers (Llywel and Llanfair ar y bryn, the parishes in the vault's census and baptism corpus).
- Baptisms of children with father Morgan and mother Rachel, c. 1750–1790 (the 1776 baptism of Morgan Morgans names this couple, but the index detail does not give the parents).
- Rachel's own baptism or marriage under a maiden name (no surname is recorded in the vault).

**I169 Hans Rutishauser and I170 Wybrata Rockenbass (Thurgau)**

- Hans's baptism to Wendel and Adelheit (Langrickenbach or Sulgen area, c. 1615–1660).
- Marriage of Hans Rutishauser and Wybrata Rockenbass (also spelt Rockenbach), with the place and date unknown.
- Wybrata's baptism.

The vault's existing Thurgau search notes ([rutishauser-search-notes-2026](rutishauser-search-notes-2026.md)) record that a Thurgau index search was made earlier. That log does not show which FamilySearch queries were used, so it doesn't settle these.

## Found

Nothing. No record was found for any of the three people. No corpus bundle was created, and no person page was changed. There was no Centre-only image to queue.

## Follow-on searches

- When FamilySearch access is confirmed by the user, resume with the not-searched list above, at 20 seconds between requests.
- Rachel: try the Llywel and Llanfair ar y bryn marriages 1760–1776 with `--spouse-given Morgan` and no spouse surname, and the baptisms with `--mother-given Rachel --father-given Morgan`.
- Holles: search the St Dunstan Stepney 1826 marriage register in a London record office source (not FamilySearch) before any further FamilySearch query, as FamilySearch has no hit so far.
- Rutishauser: try Hans's baptism with `--father-given Wendel --mother-given Adelheit` and a Thurgau place, then the Rockenbass or Rockenbach marriage.

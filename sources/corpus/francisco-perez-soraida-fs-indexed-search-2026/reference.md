# Francisco Pérez × Soraida Escobar — indexed civil search (collection **1630787**)

> **Filter error, noted 31 December 2026.** The searches here that used `f.recordType=3` or `--record-type marriage` did not search marriages. Tests of the search service show 0 = birth, 1 = marriage, 2 = death, 3 = census. A result of 0 from them does not count as a negative; they need repeating with code 1. A repeat was planned on 31 December 2026 but did not run, because FamilySearch was refusing requests (HTTP 429).

**Date:** 27 Dec 2026 · **Method:** browser-fleet profile **`familysearch`** (re-login via vault `.env`; account **TonyLewis6**). CLI `fs_search.py records` to `hr/v2/personas` **timed out / WAF**; UI search used instead.

**Collection:** Chile, Civil Registration, 1880-1933 (**1630787**).

## Query shape

All runs used **marriage year 1909–1913** (`q.marriageLikeDate.from` / `.to`), spouse **Pérez**, and UI facet **`f.recordType=3`** (marriage). Without `f.recordType=3`, spouse surname **Escobar** still returns many unrelated **birth** personas (e.g. **123** hits for **Francisco** **Pérez** + Parral) — not on-target matrimonios.

## Results (marriage filter)

| Principal | Spouse | Marriage place | **Results** |
|-----------|--------|----------------|-------------|
| Francisco | Escobar | Parral, Maule, Chile | **0** |
| Francisco | Escobar | Maule, Chile | **0** |
| Soraida | Pérez | (Chile, collection only) | **0** |
| Zoraida | Pérez | (Chile, collection only) | **0** |
| Zoraida | Pérez | Linares, Maule, Chile | **0** (same session) |

Representative URL (Parral, **0** matrimonios):

`https://www.familysearch.org/en/search/record/results?q.givenName=Francisco&q.surname=Perez&q.spouseSurname=Escobar&q.marriageLikeDate.from=1909&q.marriageLikeDate.to=1913&q.marriageLikePlace=Parral%2C%20Maule%2C%20Chile&q.collectionId=1630787&f.recordType=3`

UI text: **Historical Record Search Results (0)** · **No Results Found**.

## CLI parity check (27 Dec 2026, post-`--record-type`)

After session refresh (`fs_session_env.sh --login --check`), `fs_search.py records` with the same fields plus **`--record-type marriage`** emitted `f.recordType=3` on the personas URL but **timed out (90s)** — WAF unchanged; browser UI results above remain the authoritative indexed pass for this session.

## Interpretation

Indexed **matrimonio** rows for this couple in **1630787** for **~1910–1912** were **not** found under these name/place bands. Consistent with civil **inverted-index** negative passes on Linares-department reels ([synthesis](../../../research/perez-escobar-marriage-fs-synthesis-2026.md)).

Does **not** cover: parish-only marriages, unindexed civil actas, or registrations outside Chile civil collection.

## Related

- [francisco-perez-soraida-marriage-1910](../../wishlist/francisco-perez-soraida-marriage-1910.md)
- [Francisco Antonio Pérez](../../../people/francisco-antonio-perez-i350.md) · [Soraida Escobar](../../../people/zoraida-escobar-i351.md)
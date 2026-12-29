# Vault cleanup plan

Started 29 December 2026. Progress is measured with `make check-vault`; `--list <code>` shows the items.

| Stage | Work | Done when |
|---|---|---|
| 1. Errors | Broken links, missing files, impossible dates, unreadable `source.yaml` | All error counts are zero |
| 2. Originals | Recover authored works; repoint records; record fingerprints (`policies/originals-retention.md`) | `file-missing` and `pdf-not-kept` are zero or listed below as unobtainable |
| 3. One home per fact | Strict formats for tree, page header and `source.yaml`; generate the rest | Checker rejects any other shape |
| 4. Gaps | Direct ancestors first: missing pages, unsourced pages, links to people, text and translations | Counts only go down |

## Start counts and current counts

| Check | Start | Now |
|---|---|---|
| Broken links | 1307 | 14 |
| Lost pictures in converted text | (counted as links) | 601 |
| Unreadable or missing source.yaml | 7 | 0 |
| Tree reference errors | 3 | 0 |
| Impossible dates | 10 | 7 |
| Missing files | 13 | 1 |

## Open gaps: originals

- Onnerfors, *Freemasonry and Fraternalism in the Middle East*: not on disk or in git; `source.yaml` also points at an unrelated bundle's PDF.
- Maeda 2019 (Brill chapter): page images held, PDF not held.
- *Proche-Orient chrétien* 22 (1972): lending-restricted at Internet Archive; cited pages held.
- Dentists Register page for Stump (1902): no page image held.
- Vera Obolensky and Mahmoudieh estate PDFs formerly in `manual/`: not found on this Mac.
- David John Lewis photo `FLDavid-I-036.jpg`: in Google Drive, download timed out.

## Open gaps: dates to resolve from records

- Francisco Pérez (I350) and Rosario González: identity of the 1879 and 1882 births.
- Thomas Braithwaite generation (I559).
- Joseph Airey born after both listed parents died.
- Jeane Elizabeth Cusin aged 51 at the 1736 birth.
- Joseph Evans (I99): death date not yet filed.

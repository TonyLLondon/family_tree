---
slug: evidence-over-files
status: approved
---

# Evidence over files

A primary record beats every vault file.

## What counts

Baptism, marriage, burial, census, civil act, contemporary notice, or another record created near the event. A GEDCOM import, a tracker row, an older person page, or a collaborative tree does not override that record.

## Rules

- When JSON, YAML, prose, and the tracker disagree, follow the record.
- Canonical dates and parent links that the record supports go in `family-tree.json`. The page may discuss alternatives.
- If two records disagree, keep both visible: canonical value in JSON, the other in `birthDateAlt` or an open question, with the source. Do not silently pick.
- A policy or a cleanup pass does not invent a parent link or a date.
- If the vault does not yet show which side is right, leave the conflict marked unresolved.

## Cleanup test

A conflict is ready to clean only when the surviving fact can be pointed at a corpus reference, transcription, or cited contemporary source. Otherwise the answer is: not known yet.

---
slug: generated-coverage
status: approved
---

# Generated coverage list

`people/ancestor-coverage-list.md` is a view of the published ancestor walk. It is not a GEDCOM roster.

## Rules

- Rebuild it from `family-tree.json`, rooted at Archer `I7` and Sloan `I6`.
- Each row is a JSON id, display name, person page, and whether that page exists.
- Do not generate it from `archive/gedcom/`.

## Cleanup test

Fail when the coverage list ids are not exactly the JSON blood-line ids, or when a listed page path disagrees with JSON `personPage`.

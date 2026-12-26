---
slug: published-tree-identity
status: approved
---

# Published tree identity

A published person has **one** JSON id, **one** person page, and matching links both ways.

## Rules

- `family-tree.json` holds the live id. The next new person takes the next unused `I` number above the current maximum.
- Research notes and person pages do not mint ids. A page gets `treeId` only after the JSON row exists.
- Never reuse an id. If a page still cites an id that JSON now assigns to someone else, the page id is stale.
- `people/*.md` `treeId` and JSON `personPage` must name the same pair.
- If two JSON ids are the same human, merge them before adding parents or children. Keep the id that already holds the better-supported household, parents, or page, unless a later decision names a different survivor.
- One human, one page. A second article for the same person is a duplicate to retire or redirect, not a second identity.

## Cleanup test

Fail when any of these is true:

- two pages share a `treeId`
- a page `treeId` is absent from JSON
- JSON `personPage` points at a file whose `treeId` is a different id
- two JSON people share a `personPage`

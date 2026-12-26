---
slug: hypothesis-pages
status: approved
---

# Hypothesis pages

A researched person may have a `people/*.md` page before they belong on the published tree.

## Rules

- Status is `hypothesis` or `collateral` until a record supports putting them on the published tree.
- Those pages carry no `treeId`. Do not use a filename slug as `treeId`, and do not use a placeholder such as `I999`.
- `/chart` and the ancestor walk omit them.
- Promote to JSON only when the link is ready to publish, then assign a real unused id and set `personPage`.
- Collateral relatives who are already in JSON keep their ids. A page for a collateral person still needs the matching `treeId` once the JSON row exists.

## Cleanup test

A page with no JSON person is not automatically an error. It is an error if it claims a live or invented `treeId`, or if JSON already has that human under another id.

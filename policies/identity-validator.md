---
slug: identity-validator
status: approved
---

# Identity validator

A vault check enforces published identity, topology, vitals, tracker, and coverage.

## Rules

The check fails when any of these is true:

- a page `treeId` is a filename slug, a placeholder, or an id absent from JSON
- two pages share a `treeId`, or two JSON people share a `personPage`
- JSON `personPage` and the page `treeId` do not name the same pair
- a published page YAML parent or child disagrees with JSON
- a published page YAML vital disagrees with JSON
- a tracker slot id, or a coverage-list id, disagrees with the JSON ancestor walk

Hypothesis and collateral pages may omit `treeId`. They may not claim a live or invented id.

## Cleanup test

`scripts/validate_vault_identity.py` exits non-zero on any of those failures.

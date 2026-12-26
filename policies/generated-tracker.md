---
slug: generated-tracker
status: approved
---

# Generated tracker

`ancestor-tracker.md` is a view of the published tree. It is not a second master.

## Rules

- Slot, name, dates, id, and page come from the ancestor walk of `family-tree.json`, rooted at Archer and Sloan.
- Hand writing on the tracker is for research notes, confidence marks, and dead-end commentary.
- After JSON topology or vitals change, regenerate or rewrite the affected tracker rows so id, name, dates, and page agree with JSON and the person page.
- `people/ancestor-coverage-list.md` is likewise generated from JSON, not from the retired GEDCOM.
- A tracker row whose id names a different person in JSON is a defect.

## Cleanup test

Fail when a tracker id is missing from JSON, the JSON display name does not match the row, the linked page is missing, or the row’s parent slot disagrees with the JSON birth union.

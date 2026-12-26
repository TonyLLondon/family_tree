---
slug: json-topology
status: approved
---

# JSON topology

Parent, spouse, and child links live in `family-tree.json`.

## Rules

- The published family graph is the JSON unions and `birthUnionId` / `spouseUnionIds`.
- A person page may name those relatives in prose and YAML. YAML `father`, `mother`, `parents`, and `children` must resolve to the same JSON ids.
- Sync does not move topology. A parent or child change is a JSON edit, then a matching page edit.
- If a record names different parents from JSON, follow the record: update JSON, then the page.

## Cleanup test

Fail when a published page names a father, mother, or child whose JSON id is not the JSON parent or child of that person.

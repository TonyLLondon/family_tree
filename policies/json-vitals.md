---
slug: json-vitals
status: approved
---

# JSON vitals

Published dates, places, sex, and display names live in `family-tree.json`.

## Rules

- Edit a published vital in JSON, or copy it into JSON from a record.
- YAML may repeat the same vital for the article. Sync fills an empty JSON field from YAML. Sync does not overwrite a JSON vital that is already set.
- The website prefers the JSON vital, then YAML.
- If YAML and JSON disagree, JSON is the published value until a record settles the conflict.

## Cleanup test

Fail when a published page YAML vital disagrees with the JSON vital for the same `treeId`.

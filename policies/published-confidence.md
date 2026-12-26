---
slug: published-confidence
status: approved
---

# Published confidence

JSON may hold a parent link that is still unconfirmed.

## Rules

- Mark that person in JSON with `birthLinkStatus: unconfirmed`.
- The ancestor tracker, person-page family strip, and chart show the mark.
- An unconfirmed link may appear on the published walk. It is not treated as settled.
- Remove the mark when a record confirms the link.

## Cleanup test

Fail when a tracker row or person page presents an `unconfirmed` JSON parent link as settled.

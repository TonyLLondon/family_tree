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
- Remove the mark when a record or a printed pedigree confirms the link.
- A baptism that fits in name, place and age counts as confirmation when nothing contradicts it and no other candidate fits as well. Later records need not name the parents. Give the reasons on the person page and state the parents plainly.
- A printed family history (Burke, Cokayne, Walford, Foster, *Dictionary of National Biography* and the like) counts as confirmation. Name it on the person page.
- When printed pedigrees contradict each other on a link, publish the likelier version without the mark. Note the less likely alternative on the person page, with its source and the reason it is less likely.
- Illegitimacy does not affect a link. Mention it on the pages of the child and both parents as part of the history.
- Keep the mark when an original record contradicts the printed pedigree, or when the link rests only on a user-contributed online tree or on circumstantial evidence.

## Cleanup test

Fail when a tracker row or person page presents an `unconfirmed` JSON parent link as settled.

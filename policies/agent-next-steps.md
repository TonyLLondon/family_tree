---
slug: agent-next-steps
status: approved
---

# Agent next steps (closing messages)

Every AI reply in this repository ends with **Proposed next steps**. Those items are **agent work**, not a checklist for the user.

## What to list

Each step must be something the **agent** can do in a follow-on turn without requiring the user to travel, spend money, sign in on the user's behalf outside configured tools, or contact a third party.

Good examples:

- Update `sources/acquisition/queue.yaml`, wishlist hubs, or corpus `reference.md`.
- Search the vault, Internet Archive metadata, FamilySearch **indexed** text via `fs_search.py`, or public catalogues via curl/browser when policy allows.
- Ingest, transcribe, integrate evidence into `people/` / `topics/`, run validators, and manually reconcile `sources/acquisition/queue.yaml` against corpus when acquisition work changes.
- Draft or revise policies, playbooks, and research memos in-repo.
- Propose a policy change (per [self-improving.md](self-improving.md)).

Frame steps as actions the user may **approve, skip, or redirect** for the agent—not errands assigned to the user.

## What not to list

Do **not** put these in **Proposed next steps**:

- **Physical visits** (British Library, FamilySearch center, archives, libraries).
- **Purchases**, subscriptions, donations, or “buy the book/PDF.”
- **Contacting** anyone (email, phone, forums, FOIA, reprographics orders).
- **Account or payment flows** only the user can complete (unless the user explicitly asked the agent to walk through a step they are doing live).

Human-only acquisition paths belong in **wishlist playbooks** ([`sources/wishlist/`](../sources/wishlist/)), queue `notes`, or `blocked` rows—not in closing **Proposed next steps**.

## Relation to other policies

- Do not use proposed next steps to solicit **push** or **deploy** unless the user brought up shipping; see [incremental-local-commits.md](incremental-local-commits.md).
- Agents may still **pursue** acquirable sources per [source-acquisition.md](source-acquisition.md); closing steps should name the **next agent attempt** (e.g. IA search, catalog scrape), not “visit the center.”

## When the task is done

Say the task is finished if it is. Still offer one or more **agent** follow-ons (e.g. reconcile queue rows, cross-link playbooks, run check script)—not a travel or shopping list.
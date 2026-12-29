---
slug: agent-next-steps
status: approved
---

# Agent next steps (closing messages)

Every AI reply in this repository ends with **Proposed next steps**. Those items are **agent work**, not a checklist for the user.

## No user lookups (entire reply)

Agents **do not** delegate research chores to the user in the main body, in **Proposed next steps**, or in sign-offs.

**Banned** (and close variants):

- “Look up … in Explore / WorldCat / … and paste the shelfmark / URL.”
- “When you have X, send it / tell me.”
- “Drop / add … to `manual/` (or `media/`).”
- “You can search …” as a substitute for the agent running the search.
- “Confirm on your end …” for facts the agent can fetch with vault tooling (curl, `fs_search.py`, browser-fleet, IA metadata, public catalog APIs).

**Required instead:**

- Run the lookup in-thread (or schedule the next **agent** pass): write results into `reference.md`, playbooks, `research/`, or queue `notes`.
- If a catalogue blocks bots (**403**, login wall), say what failed, what was tried, and put the **next agent attempt** in **Proposed next steps** (e.g. browser-fleet on Explore)—not homework for the user.
- Physical reading-room visits stay in wishlists and `blocked` rows; agents document **what** to request on shelf, not “go find the call number yourself.”

See also [source-acquisition.md](source-acquisition.md) (agents pursue sources; record attempts in the vault).

## What to list

Each step must be something the **agent** can do in a follow-on turn without requiring the user to travel, spend money, sign in on the user's behalf outside configured tools, or contact a third party.

Good examples:

- Update `sources/acquisition/queue.yaml`, wishlist hubs, or corpus `reference.md`.
- Search the vault, Internet Archive metadata, FamilySearch **indexed** text via `fs_search.py`, **FamilySearch Tree API** (`platform/tree/persons/{id}` via fleet tab + Bearer), or public catalogues via curl/browser when policy allows.
- Ingest, transcribe, integrate evidence into `people/` / `topics/`, run validators, and manually reconcile `sources/acquisition/queue.yaml` against corpus when acquisition work changes.
- Draft or revise policies, playbooks, and research memos in-repo.
- Propose a policy change (per [self-improving.md](self-improving.md)).

Frame steps as actions the user may **approve, skip, or redirect** for the agent—not errands assigned to the user.

## What not to list

Do **not** put these in **Proposed next steps**:

- **Any user action** — steps must not assume the user will do something in a later turn (visit, shop, sign in, upload, paste, confirm, or “when you have …”).
- **File drops** — never ask the user to add files to **`manual/`**, **`media/`**, or the repo. Do not write “drop the PDF in `manual/`,” “when you scan …,” or “after your visit, add images …” as a proposed step. The agent may **check** those paths and process what is already there; the step must be framed as **agent** work (e.g. “Scan gitignored `manual/` for unfiled Wright PDFs and ingest if found”), not a homework handoff.
- **Physical visits** (British Library, FamilySearch center, archives, libraries).
- **Purchases**, subscriptions, donations, or “buy the book/PDF.”
- **Contacting** anyone (email, phone, forums, FOIA, reprographics orders).
- **Account or payment flows** only the user can complete (unless the user explicitly asked the agent to walk through a step they are doing live).

Human-only acquisition paths belong in **wishlist playbooks** ([`sources/wishlist/`](../sources/wishlist/)), queue `notes`, or `blocked` rows—not in closing **Proposed next steps**.

## Vault section headings (not chat closings)

| Location | Use | Avoid |
|----------|-----|--------|
| `research/` | **Open gaps**, **Search backlog**, **Acquisition paths**, **Blocked channels** | **Recommended next steps**, **## Next steps** |
| `sources/corpus/<slug>/reference.md` | **Follow-on searches**, **Follow-on transcription**, **Open gaps** | Same avoid list |
| `sources/wishlist/` playbooks | **Acquisition paths**, **After a visit** (human paths as documentation) | Mimicking agent **Proposed next steps** |
| `people/` / `topics/` / `stories/` | **Open questions**, **Outstanding records** (reader-facing) | **Next steps** as a section title |

Memos and playbooks may describe human visits or purchases as **documented context**; they do not replace **Proposed next steps** at the end of a thread.

## Relation to other policies

- Do not use proposed next steps to solicit **push** or **deploy** unless the user brought up shipping; see [incremental-local-commits.md](incremental-local-commits.md).
- Agents may still **pursue** acquirable sources per [source-acquisition.md](source-acquisition.md); closing steps should name the **next agent attempt** (e.g. IA search, catalog scrape), not “visit the center.”

## When the task is done

Say the task is finished if it is. Still offer one or more **agent** follow-ons (e.g. reconcile queue rows, cross-link playbooks, run check script)—not a travel or shopping list.
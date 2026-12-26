---
slug: familysearch-session-harvest
status: approved
---

# FamilySearch session harvest

Refresh the CLI bearer token used by `scripts/fs_search.py` without pasting secrets into chat or committing passwords.

## What the CLI needs

FamilySearch HTTP APIs expect the **`fssessionid`** cookie value as a Bearer token (stored in `scripts/fs_search.py` as `FS_BEARER_TOKEN`). Indexed search, record `detail`, and many civil-register **`image`** downloads use that token. Tokens expire; refresh before a long harvest pass.

## Credentials (one place)

| Store | Contents |
|-------|----------|
| Repo root **`.env`** (gitignored) | `FS_USERNAME`, `FS_PASSWORD` — copy from [`.env.example`](../.env.example) |
| **`scripts/fs_search.py`** | `FS_BEARER_TOKEN` — session only; refresh locally |
| **`/tmp/fs-lease.txt`** | Optional browser-fleet lease for `token-fleet --write` when the profile is already signed in |

Never commit `.env`, lease files, or chat logs that contain credentials. Do not print usernames or passwords in thread replies or script stdout. AI threads use `.env` on disk or `request_secret`; they do not ask the user to paste a password in chat.

## Prerequisites

Same stack as the repo browser-fleet guide: [research/browser-fleet.md](../research/browser-fleet.md). Run `mcpbundles local call browser-fleet fleet_doctor`; when it passes, run `scripts/fs_session_harvest.py` — **no MCPBundles restart**.

## Browser (required for login)

Use **browser-fleet** with the named Chrome profile **`familysearch`** (`~/.browser-fleet/profiles/named/familysearch`). On this Mac call tools via **MCPBundles local MCP** (`mcpbundles local call browser-fleet …`), not Cursor preview tools or Playwright.

1. **`fleet_acquire`** — `profile: "familysearch"`, distinct `owner` string per task.
2. **`fleet_navigate`** — open the **FamilySearch-hosted** sign-in URL (see below). Do not start on `ident.familysearch.org` alone; marketing pages often block or bounce fleet navigation.
3. **`fleet_evaluate`** — fill the login form with React-safe input events and `form.requestSubmit()`. Plain `.value =` or fleet `type` often fails on this form.
4. **`fleet_evaluate`** — read `document.cookie` for `fssessionid=…`.
5. Write token → `FS_BEARER_TOKEN` (harvest script or `token-fleet --write`).
6. **`fleet_release`** when finished.

**Sign-in URL that works:**

`https://www.familysearch.org/auth/familysearch/login?lang=en`

After login, the tab should land on the member portal; `scripts/fs_search.py check` should print the account display name.

### Login evaluate snippet (reference)

The harvest script embeds this pattern: set the native input value descriptor, dispatch `input` and `change`, then `requestSubmit()` on the first `form`. Fields: `input[name=username]`, `input[type=password]`.

### If the profile is already signed in

Skip password login — acquire a lease, open any FamilySearch page in that tab, then copy the cookie:

```bash
mcpbundles local call browser-fleet fleet_acquire \
  '{"owner":"<task>","profile":"familysearch","new_window":true}'
# copy lease_token from JSON → /tmp/fs-lease.txt
mcpbundles local call browser-fleet fleet_navigate \
  '{"lease_token":"<token>","url":"https://www.familysearch.org/en/home/portal/","wait_until":"load"}'
.venv/bin/python scripts/fs_search.py token-fleet --write --check --lease <token>
mcpbundles local call browser-fleet fleet_release '{"lease_token":"<token>"}'
```

See [research/browser-fleet.md](../research/browser-fleet.md) for `fm-browser-fleet.sh` vs `mcpbundles local call`.

## Repeatable refresh

From repo root (MCPBundles signed in; browser-fleet MCP connected):

```bash
.venv/bin/python scripts/fs_session_harvest.py
.venv/bin/python scripts/fs_search.py check
```

Options: `--no-write` (print token length only), `--keep-lease` (skip `fleet_release`).

## Verification

| Check | Meaning |
|-------|---------|
| `fs_search.py check` | `platform/users/current` returns the logged-in name |
| `fs_search.py detail <id>` | Indexed record JSON loads |
| `fs_search.py image <id> -o …` | See **Image access** below |

## Image access

| Class | CLI behaviour |
|-------|----------------|
| **Open indexed civil** (e.g. many Chile deaths) | `image` / `fetch` with Bearer token at high width (e.g. 3000px); file into `sources/corpus/<slug>/images/` and link from `reference.md`. |
| **FamilySearch Center / affiliate only** | `fs_search.py` warns and HTTP `image` may **403** even with a valid session. Use browser-fleet relay (`fetch(…, { credentials: 'include' })` in `fleet_evaluate`) or download at an FSC; file binaries like any other evidence. |

Indexed text alone is not enough when handwriting matters; prefer a legible image in the corpus. If only the index is available, capture it in `reference.md` and leave the register image as a wishlist item.

## Git and deploy

Refreshing `FS_BEARER_TOKEN` is **local working state**. Do not commit token updates unless the user explicitly asks to share a refreshed token in the repo (private clone). Never push passwords or lease secrets.

## Related vault rules

- Reader-facing pages cite **corpus** references, not live FamilySearch URLs ([`AGENTS.md`](../AGENTS.md)).
- Primary register text beats indexes ([`evidence-over-files.md`](evidence-over-files.md)).
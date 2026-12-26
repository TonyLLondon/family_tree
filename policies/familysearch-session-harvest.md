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
| **`scripts/fs_search.py`** | `FS_BEARER_TOKEN` — placeholder in git; optional local refresh |
| **`FS_SESSION_BEARER`** (shell env) | **Preferred for agents:** live `fssessionid` from fleet; `fs_search.py` reads env before `FS_BEARER_TOKEN` |
| **`/tmp/fs-lease.txt`** | Latest fleet lease when using `fs_session_env.py` / `token-fleet` |

Never commit `.env`, lease files, or chat logs that contain credentials. Do not print usernames or passwords in thread replies or script stdout. AI threads use `.env` on disk or `request_secret`; they do not ask the user to paste a password in chat.

## Prerequisites

Same stack as the repo browser-fleet guide: [research/browser-fleet.md](../research/browser-fleet.md). Run `mcpbundles local call browser-fleet fleet_doctor`; when it passes, run `scripts/fs_session_harvest.py` — **no MCPBundles restart**.

## Browser (required for login)

Use **browser-fleet** with the named Chrome profile **`familysearch`** (`~/.browser-fleet/profiles/named/familysearch`). On this Mac call tools via **MCPBundles local MCP** (`mcpbundles local call browser-fleet …`), not Cursor preview tools or Playwright.

1. **`fleet_acquire`** — `profile: "familysearch"`, distinct `owner` string per task.
2. **`fleet_navigate`** — open the **FamilySearch-hosted** sign-in URL (see below). Do not start on `ident.familysearch.org` alone; marketing pages often block or bounce fleet navigation.
3. **`fleet_evaluate`** — fill the login form (React-safe `input`/`change`, then **Sign in** button click). Plain `.value =` or fleet `type` often fails.
4. **`fleet_evaluate`** — read `fssessionid` from `document.cookie`, then verify with **`Authorization: Bearer <fssessionid>`** on `GET …/platform/users/current`. **Do not** treat `fetch(…, { credentials: 'include' })` alone as proof of login — it often returns **401** even when the Bearer token is valid (see `scripts/fs_session_fleet.py`).
5. Export token → `FS_SESSION_BEARER` (`fs_session_env.sh`) or `FS_BEARER_TOKEN` (`fs_session_harvest.py` / `token-fleet --write`).
6. **`fleet_release`** when finished (unless `--keep-lease` for image relay).

**Sign-in URL that works:**

`https://www.familysearch.org/auth/familysearch/login?lang=en`

After login, the tab should land on the member portal; `scripts/fs_search.py check` should print the account display name.

### Login evaluate snippet (reference)

The harvest script embeds this pattern: set the native input value descriptor, dispatch `input` and `change`, then `requestSubmit()` on the first `form`. Fields: `input[name=username]`, `input[type=password]`.

### If the profile is already signed in (preferred)

Use **`scripts/fs_session_env.sh`** — works with **embedded** fleet (no HTTP `:9477`):

```bash
eval "$(scripts/fs_session_env.sh)"
.venv/bin/python scripts/fs_search.py check
# optional one-shot:
scripts/fs_session_env.sh --check
```

`token-fleet --write` only when **`curl -s http://127.0.0.1:9477/v1/status`** returns JSON (standalone serve). Otherwise embedded MCP + `fs_session_env` only.

See [research/browser-fleet.md](../research/browser-fleet.md).

## Repeatable refresh

From repo root (MCPBundles signed in; browser-fleet MCP connected):

```bash
scripts/fs_session_env.sh --check              # signed-in profile → env only (no git write)
# if that fails (logged out or stale cookie):
scripts/fs_session_env.sh --login --check      # logout + .env login + export + check
# or write into fs_search.py:
.venv/bin/python scripts/fs_session_harvest.py
.venv/bin/python scripts/fs_search.py check
```

`fs_session_harvest.py` options: `--no-write`, `--keep-lease`. **`fs_session_env.py`**: `--keep-lease` for a follow-on fleet relay in the same tab.

## FS blocking matrix (agents)

| Symptom | Layer | Meaning | Next step |
|---------|--------|---------|-----------|
| **`check` → 401** | API auth | No valid Bearer (placeholder token or expired `FS_SESSION_BEARER`) | `fs_session_env.sh --check` or harvest login |
| **`records` / `detail` OK, `fetch`/`image` → 403** | Image CDN | Session may be fine; DeepZoom download path blocked, rate-limited, or **FSC-only** | **Stop** bulk `fetch` loops. ≤10 images, refresh env, then **fleet relay** or corpus index only |
| **403 + “FamilySearch Center” warning** | Policy / film | **Expected** at home for some parish films | Transcribe indexed `detail`; ARK in `reference.md`; image via centre or `fleet_evaluate` + `credentials: 'include'` |
| **`token-fleet` → connection refused :9477** | Tooling | Embedded fleet; not an auth failure | Use **`fs_session_env`**, not HTTP harvest |
| **`harvest.py` → not authenticated after login** | Login automation | React form, 2FA, or `.env` credentials | Headed **`familysearch`** profile: `…/en/auth/logout`, sign in on `auth/familysearch/login`, then **`fs_session_env --check`** |
| **Portal shows name, cookie exists, tab `fetch` with credentials only → 401** | Verification bug / stale token | Cookie-only platform fetch is **not** a valid check | Use **`Authorization: Bearer <fssessionid>`** (see `fs_session_fleet.py`) or `fs_session_env.sh --check` |
| **Bearer check → 401 after logout/login** | Stale or expired `fssessionid` | Real auth failure | `fs_session_env.sh --login --check`; complete 2FA in headed Chrome if prompted |
| **Search UI / `records` → 0 hits** | Coverage | Not the same as 403 | Local film index, civil wishlist, or different query — don’t retry `fetch` |
| **Many `fetch` 403 after earlier OK** | Abuse / expiry | CDN cut mid-batch | New `fs_session_env`; smaller batches with pauses; use November **probe JPEGs** offline |

### Chile / DGS harvest discipline

1. `fs_session_env.sh --check` before any `fetch dgs:…` pass.
2. Batch **≤10** frames; **exit batch on first 403** and switch to relay or offline probes ([`parral-matrimonio-index-dgs-map-2026`](../sources/corpus/parral-matrimonio-index-dgs-map-2026/reference.md)).
3. Prefer **`detail` + `reference.md`** for evidence; images when class is **open indexed civil**, not centre-only.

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
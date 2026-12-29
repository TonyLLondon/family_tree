---
slug: bl-catalogue-session-harvest
status: approved
---

# British Library catalogue session harvest

Refresh the Primo JWT used by `scripts/bl_search.py` without pasting secrets into chat or committing passwords.

## What the CLI needs

`scripts/bl_search.py` calls `https://catalogue.bl.uk/primaws/rest/pub/*` with **`Authorization: Bearer <JWT>`** — the same token the signed-in [catalogue.bl.uk](https://catalogue.bl.uk/) web app sends on `primaws` requests. JWTs expire; refresh before a long cataloguing pass.

## Credentials (one place)

| Store | Contents |
|-------|----------|
| Repo root **`.env`** (gitignored) | `BL_USERNAME` (reader email), `BL_PASSWORD` — copy from [`.env.example`](../.env.example) |
| Repo root **`.env`**, `BL_SESSION_BEARER` | Current JWT. The harvest scripts write it; `bl_search.py` reads it. Never stored in a tracked file and never printed. |
| **`/tmp/bl-lease.txt`** | Latest fleet lease when using `bl_session_env.py` |

Never commit `.env`, lease files, or chat logs that contain credentials or live JWTs.

## Browser (required for login)

Use **browser-fleet** with named Chrome profile **`bl-catalogue`** (`~/.browser-fleet/profiles/named/bl-catalogue`). Call tools via **MCPBundles local MCP** (`mcpbundles local call browser-fleet …`), not Cursor preview tools.

1. **`fleet_acquire`** — `profile: "bl-catalogue"`.
2. Catalogue home → user menu → **Log In** → **Registered Readers** → Azure B2C email/password (from `.env`; React-safe `input`/`change` in `projects/platform_sessions/runner/british_library_session_fleet.py`).
3. After redirect, harvest JWT from browser storage or a warmed `primaws` request.
4. Verify with a sample `GET …/primaws/rest/pub/pnxs` (see `bl_search.py check`).
5. **`fleet_release`** when finished (unless `--keep-lease`).

## Speed

Each **fleet** call is a subprocess round-trip — avoid Python loops that poll `location.href` every 1–2 s (that was causing multi-minute logins). `british_library_session_fleet.py` keeps B2C waits **inside one browser `evaluate`**.

| Path | Typical time |
|------|----------------|
| Profile **already signed in** | `bl_session_env.sh --check` — a few fleet calls (~10–20 s) |
| **Full login** from `.env` | `--login` — one Azure email/password pass (~30–45 s) |

Use `--login` only when `--check` fails.

## Repeatable refresh

From repo root (browser-fleet doctor OK):

```bash
scripts/bl_session_env.sh --check              # signed-in profile → refresh `.env` (fast)
scripts/bl_session_env.sh --login --check      # .env login if logged out
.venv/bin/python scripts/bl_session_harvest.py --login
.venv/bin/python scripts/bl_search.py check
```

`bl_session_harvest.py`: `--no-write`, `--keep-lease`. **`make bl-check`** runs env export + `bl_search.py check`.

## Rate limiting

`bl_search.py` enforces **≥1 s** between HTTP requests. Agents should batch catalogue lookups, avoid tight loops, and refresh the JWT when `check` or searches return **401/403**.

## Git and deploy

The token lives only in the gitignored `.env`. Never commit it or a password.

## Related

- Implementation hub: [`projects/platform_sessions/`](../projects/platform_sessions/AGENTS.md)
- St Pancras playbook: [sources/wishlist/british-library.md](../sources/wishlist/british-library.md)
- FamilySearch parallel: [familysearch-session-harvest.md](familysearch-session-harvest.md)
- Umbrella: [platform-sessions.md](platform-sessions.md)
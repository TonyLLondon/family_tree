---
slug: platform-sessions
status: approved
---

# Platform sessions (hub)

Genealogy **search CLIs** live under `scripts/`. **Login and bearer harvest** for those APIs live under [`projects/platform_sessions/`](../projects/platform_sessions/) with per-provider policies below.

## Layout

| Piece | Location |
|-------|----------|
| Hub playbook | [`projects/platform_sessions/AGENTS.md`](../projects/platform_sessions/AGENTS.md) |
| Status dashboard | [`projects/platform_sessions/state.md`](../projects/platform_sessions/state.md) |
| Fleet + harvest code | [`projects/platform_sessions/runner/`](../projects/platform_sessions/runner/) |
| Stable entrypoints | `scripts/fs_session_*.py`, `scripts/bl_session_*.py`, `*_session_env.sh` (**shims** into `runner/`) |
| API clients | `scripts/fs_search.py`, `scripts/bl_search.py`, `scripts/fmp_search.py` |

## Providers

| Provider | Policy | Profile | Env override |
|----------|--------|---------|----------------|
| FamilySearch | [familysearch-session-harvest.md](familysearch-session-harvest.md) | `familysearch` | `FS_SESSION_BEARER` |
| British Library catalogue | [bl-catalogue-session-harvest.md](bl-catalogue-session-harvest.md) | `bl-catalogue` | `BL_SESSION_BEARER` |
| FindMyPast | _(none — manual token only)_ | — | paste in `fmp_search.py` |
| Iran Press Archive | [irdc-session-harvest.md](irdc-session-harvest.md) | `family-tree` | `IRDC_USERNAME` / `IRDC_PASSWORD` in `.env` |

## Shared rules

- Browser: **browser-fleet** via MCPBundles local MCP — [browser-fleet-vault.md](browser-fleet-vault.md).
- Credentials: repo **`.env`** only; never commit passwords or live JWTs.
- Prefer **session env vars** over patching `*_BEARER_TOKEN` in search scripts during agent work.
- `make fs-check` / `make bl-check` at repo root for a quick auth smoke test.
- **FamilySearch indexed record search:** **Try `fs_search.py records` first.** When personas **timeout / 403**, use **browser-fleet** profile **`familysearch`** per [familysearch-session-harvest.md § Indexed record search (browser)](familysearch-session-harvest.md#indexed-record-search-browser) (any event type; add UI `f.recordType` when disambiguating vitals).

Provider-specific blocking matrices, rate limits, and login URLs stay in each provider policy file.
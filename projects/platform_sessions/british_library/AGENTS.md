# British Library catalogue session harvest

**Policy:** [`policies/bl-catalogue-session-harvest.md`](../../../policies/bl-catalogue-session-harvest.md)  
**Search CLI:** [`scripts/bl_search.py`](../../../scripts/bl_search.py)  
**Runner:** [`runner/british_library_session_fleet.py`](../runner/british_library_session_fleet.py), [`british_library_session_env.py`](../runner/british_library_session_env.py), [`british_library_session_harvest.py`](../runner/british_library_session_harvest.py)

## Credentials

| Key | Store |
|-----|--------|
| `BL_USERNAME`, `BL_PASSWORD` | Repo `.env` (reader email + password) |
| `BL_SESSION_BEARER` | Shell (from `bl_session_env.sh`) — **preferred for agents** |
| `BL_BEARER_TOKEN` | `bl_search.py` — optional local fallback |

## Chrome profile

**`bl-catalogue`** — `~/.browser-fleet/profiles/named/bl-catalogue`

Flow: catalogue home → user menu → **Log In** → **Registered Readers** → Azure B2C.

## Commands

```bash
scripts/bl_session_env.sh --check
scripts/bl_session_env.sh --login --check
.venv/bin/python scripts/bl_session_harvest.py
make bl-check
```

`--check` and `make bl-check` harvest a reader JWT. If the `bl-catalogue` profile is a guest, the runner logs in from `.env` itself: user menu → **Log in** → **Registered Readers**, Azure password (or `$Config` POST when Fabric leaves the form blank), then trust/KMSI interrupts. Catalogue clicks return immediately; Python waits for the next page because a navigation kills an in-flight `evaluate`. Logout, when needed, waits for the SAML round-trip instead of navigating away mid-logout.

Shelf / site: `.venv/bin/python scripts/bl_search.py search "…" --local-first --skip-delivery N`.

## Related vault

St Pancras playbook: [`sources/wishlist/british-library.md`](../../../sources/wishlist/british-library.md)
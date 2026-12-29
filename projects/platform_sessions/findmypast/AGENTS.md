# FindMyPast session harvest (blocked)

**Search CLI:** [`scripts/fmp_search.py`](../../../scripts/fmp_search.py)  
**Status:** No automated fleet harvest. Session described as **dead / unmaintained** until a `runner/findmypast_session_*.py` exists.

## Current workaround

1. Sign in to FindMyPast in a normal browser.
2. Copy `access_token` (and tile session if needed) from Application → Cookies.
3. Paste into `FMP_ACCESS_TOKEN` / `FMP_TILE_SESSION` constants in `scripts/fmp_search.py` (local only — do not commit live tokens).

## Future wiring

When re-enabled, mirror FamilySearch/BL:

- Named profile e.g. `findmypast`
- `.env` keys `FMP_USERNAME` / `FMP_PASSWORD` in [`.env.example`](../../../.env.example)
- Policy `policies/findmypast-session-harvest.md` + shim `scripts/fmp_session_env.sh`
- Shared helpers from [`runner/shared/browser_fleet.py`](../runner/shared/browser_fleet.py)

Until then, agents should not assume FMP CLI auth works.
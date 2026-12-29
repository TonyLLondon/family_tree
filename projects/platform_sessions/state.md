# `projects/platform_sessions/state.md`

Live dashboard for API session harvests. Hand-edit when you verify a provider.

**Last updated:** 2026-12-27

## Provider status

| Provider | Harvest | Profile | Lease file | Make target | Notes |
|----------|---------|---------|------------|-------------|-------|
| FamilySearch | ✅ fleet + `.env` | `familysearch` | `/tmp/fs-lease.txt` | `make fs-check` | 2FA may require headed Chrome |
| BL catalogue | ✅ fleet + `.env` | `bl-catalogue` | `/tmp/bl-lease.txt` | `make bl-check` | Reader login via Azure B2C; avoid anonymous guest JWT |
| FindMyPast | ❌ manual only | — | — | — | Paste token in `scripts/fmp_search.py`; no `runner/` harvest yet |

## Implementation root

`projects/platform_sessions/runner/` — `scripts/fs_session_*.py` and `scripts/bl_session_*.py` are shims.

## Last verification

2026-12-27: Cold logout then `bl_session_env.py --check` signed the reader back in with no manual logout hint. `make bl-check` OK as Reader. Azure Fabric login can stay on **AADSTS50058** with an empty form; harvest then POSTs credentials from `$Config` and continues the trust/KMSI interrupts.
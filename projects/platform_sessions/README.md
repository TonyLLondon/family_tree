# Platform sessions

Browser-fleet **login + token harvest** for genealogy APIs used by the vault. Search CLIs stay at repo root in [`scripts/`](../../scripts/) (`fs_search.py`, `bl_search.py`, `fmp_search.py`); session automation lives here.

## Layout

| Path | Role |
|------|------|
| [`AGENTS.md`](AGENTS.md) | Hub playbook (read first) |
| [`state.md`](state.md) | Which providers work, profile names, last check |
| [`runner/`](runner/) | Python: fleet acquire/login/harvest + `shared/browser_fleet.py` |
| [`familysearch/AGENTS.md`](familysearch/AGENTS.md) | FS profile `familysearch`, `FS_SESSION_BEARER` |
| [`british_library/AGENTS.md`](british_library/AGENTS.md) | BL profile `bl-catalogue`, `BL_SESSION_BEARER` |
| [`findmypast/AGENTS.md`](findmypast/AGENTS.md) | FMP stub (manual token only; fleet harvest not wired) |

## Policies

| Slug | File |
|------|------|
| Hub | [`policies/platform-sessions.md`](../../policies/platform-sessions.md) |
| FamilySearch | [`policies/familysearch-session-harvest.md`](../../policies/familysearch-session-harvest.md) |
| British Library | [`policies/bl-catalogue-session-harvest.md`](../../policies/bl-catalogue-session-harvest.md) |

## Quick commands (repo root)

```bash
make fs-check    # FamilySearch
make bl-check    # BL catalogue
eval "$(scripts/fs_session_env.sh)"
eval "$(scripts/bl_session_env.sh)"
```

Legacy paths `scripts/fs_session_*.py` and `scripts/bl_session_*.py` are **thin shims** into `runner/`.
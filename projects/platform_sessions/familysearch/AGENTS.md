# FamilySearch session harvest

**Policy:** [`policies/familysearch-session-harvest.md`](../../../policies/familysearch-session-harvest.md)  
**Search CLI:** [`scripts/fs_search.py`](../../../scripts/fs_search.py)  
**Runner:** [`runner/familysearch_session_fleet.py`](../runner/familysearch_session_fleet.py), [`familysearch_session_env.py`](../runner/familysearch_session_env.py), [`familysearch_session_harvest.py`](../runner/familysearch_session_harvest.py)

## Credentials

| Key | Store |
|-----|--------|
| `FS_USERNAME`, `FS_PASSWORD` | Repo `.env` |
| `FS_SESSION_BEARER` | Shell (from `fs_session_env.sh`) — **preferred for agents** |
| `FS_BEARER_TOKEN` | `fs_search.py` — optional local fallback |

## Chrome profile

**`familysearch`** — `~/.browser-fleet/profiles/named/familysearch`

Sign-in URL: `https://www.familysearch.org/auth/familysearch/login?lang=en`

## Commands

```bash
scripts/fs_session_env.sh --check
scripts/fs_session_env.sh --login --check
.venv/bin/python scripts/fs_session_harvest.py          # writes FS_BEARER_TOKEN
make fs-check
```

After export: `eval "$(scripts/fs_session_env.sh)"` then `fs_search.py` subcommands. For **`records`**, try CLI first; use the UI playbook below only when personas WAF-blocks (below).

## Indexed record search (WAF fallback)

When `fs_search.py records` **times out** or **403** on `hr/v2/personas`:

1. `mcpbundles local call browser-fleet fleet_acquire` — `profile=familysearch`, task `owner`.
2. If tab Bearer check → **401** or UI **“sign in to see all available results”**, call **`login_via_fleet(lease, …)`** from [`familysearch_session_fleet.py`](../runner/familysearch_session_fleet.py) with repo `.env` (while holding the lease — do not run `fs_session_env.sh --login` in parallel on the same profile).
3. `fleet_navigate` to `/en/search/record/results?…` — mirror CLI `q.*` params; add **`f.recordType`** when the question is one vital type (e.g. **`3`** = marriage — see policy [Record-type facets](../../../policies/familysearch-session-harvest.md#record-type-facets)).
4. `fleet_evaluate` → result count; write [`sources/corpus/`](../../../sources/corpus/) `reference.md`.
5. `fleet_release`.

Full steps: policy [§ Indexed record search (browser)](../../../policies/familysearch-session-harvest.md#indexed-record-search-browser).

## Image / 403 discipline

See policy **FS blocking matrix** before bulk `fetch` or `image` downloads.
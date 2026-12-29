# Agent playbook — `projects/platform_sessions/`

Refresh **API bearer tokens** for vault search CLIs using **browser-fleet** and **`.env` credentials**. Read [`README.md`](README.md) for the folder map.

## When to use this project vs `scripts/`

| Task | Where |
|------|--------|
| Catalogue search, film/`fetch`, record detail, image fetch | `scripts/fs_search.py`, `scripts/bl_search.py`, `scripts/fmp_search.py` |
| FamilySearch **indexed record search** (any `records` query) | **`fs_search.py records` first**; **browser-fleet** `familysearch` when personas WAF-blocks — [policy § Indexed record search](../../policies/familysearch-session-harvest.md#indexed-record-search-browser) |
| Export `FS_SESSION_BEARER` / `BL_SESSION_BEARER` for a shell | `scripts/*_session_env.sh` (shims → `runner/*_session_env.py`) |
| Log in + optional patch `*_BEARER_TOKEN` in the search script | `scripts/*_session_harvest.py` |
| Change login flow, fleet helpers, verification | **`runner/`** — then keep `scripts/` shims working |

**Do not** use Cursor `preview_*` for these flows. Use MCPBundles **browser-fleet** per [`policies/browser-fleet-vault.md`](../../policies/browser-fleet-vault.md).

## Providers

| Provider | Status | Profile | Env var (preferred) | Per-provider playbook |
|----------|--------|---------|---------------------|------------------------|
| **FamilySearch** | Working (fleet + `.env`) | `familysearch` | `FS_SESSION_BEARER` | [`familysearch/AGENTS.md`](familysearch/AGENTS.md) |
| **British Library catalogue** | Working (fleet + `.env`) | `bl-catalogue` | `BL_SESSION_BEARER` | [`british_library/AGENTS.md`](british_library/AGENTS.md) |
| **FindMyPast** | Blocked | _(none yet)_ | `FMP_ACCESS_TOKEN` (manual paste in `fmp_search.py`) | [`findmypast/AGENTS.md`](findmypast/AGENTS.md) |

Update [`state.md`](state.md) when you confirm or break a provider.

## Standard agent flow

1. `mcpbundles local call browser-fleet fleet_doctor` (or rely on harvest script’s doctor check).
2. **Fast path:** `scripts/<provider>_session_env.sh --check`. FamilySearch prints an `export` line; the British Library one writes `BL_SESSION_BEARER` to `.env` and prints nothing secret.
3. **Logged out:** `scripts/<provider>_session_env.sh --login --check` (reads `.env`; user completes 2FA in headed Chrome if needed).
4. Run the search CLI with env set: `make fs-check` / `make bl-check`, or `eval "$(scripts/fs_session_env.sh)"` then ad-hoc queries.
5. **`fleet_release`** is automatic unless `--keep-lease` (image relay in same tab).

## Shared code

[`runner/shared/browser_fleet.py`](runner/shared/browser_fleet.py): `fleet_call`, acquire/release, navigate, evaluate, `load_dotenv`, generic login form JS.

Provider modules:

- [`runner/familysearch_session_fleet.py`](runner/familysearch_session_fleet.py)
- [`runner/british_library_session_fleet.py`](runner/british_library_session_fleet.py)

## Adding a provider

1. Subfolder `<slug>/AGENTS.md` + policy `policies/<slug>-session-harvest.md` if new.
2. `runner/<slug>_session_fleet.py` (+ env/harvest as needed).
3. Shim scripts under `scripts/` so `Makefile` and docs stay stable.
4. Row in [`policies/platform-sessions.md`](../../policies/platform-sessions.md) and root [`AGENTS.md`](../../AGENTS.md) policy table if approved.

## Secrets

- Passwords only in **`.env`** (gitignored). Never print in chat or commit.
- Prefer **`FS_SESSION_BEARER` / `BL_SESSION_BEARER`** over patching search scripts during agent work.
- Lease files: `/tmp/fs-lease.txt`, `/tmp/bl-lease.txt`.
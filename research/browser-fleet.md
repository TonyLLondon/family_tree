# browser-fleet — repo guide

Headed Chrome pool for authenticated sites and gated downloads. Checkout lives under `mcp_bundles` → `internal_github_repos/browser-fleet`; wrapper script: `/Users/tonylewis/Documents/Projects/firstmate/bin/fm-browser-fleet.sh`.

## Two ways the API can run

| Mode | How you know | What to do |
|------|----------------|------------|
| **Embedded (usual on this Mac)** | `mcpbundles local call browser-fleet fleet_doctor` → `server.mode: mcp_embedded`, `server.reachable: true` | Use **`mcpbundles local call browser-fleet <tool> '<json>'`**. MCPBundles Desktop must be running and signed in. |
| **Standalone serve** | `curl -s http://127.0.0.1:9477/v1/status` returns JSON | Use **`fm-browser-fleet.sh`** or HTTP from scripts (`token-fleet`, IRDC/RA runners on port **9477**). |

**Do not** infer fleet is down from `curl` failing while **`mcpbundles local call browser-fleet`** works. Embedded mode hosts the API inside Desktop, not as a separate `browser-fleet serve` process.

**Do not** restart MCPBundles when `fleet_doctor` already reports `ok: true`. Restart or reconnect the **browser-fleet** MCP only when local calls fail (timeout, handshake error, `server.reachable: false`).

### Health check (run this first)

```bash
mcpbundles local list
mcpbundles local call browser-fleet fleet_doctor
```

Expect `ok: true`, `server.reachable: true`. Chrome debug slots use ports from **19522** upward (`~/.browser-fleet/`).

## Calling tools

**Preferred (embedded):**

```bash
mcpbundles local call browser-fleet fleet_acquire \
  '{"owner":"my-task","profile":"familysearch","new_window":true}'
mcpbundles local call browser-fleet fleet_navigate \
  '{"lease_token":"<token>","url":"https://example.com/","wait_until":"load"}'
mcpbundles local call browser-fleet fleet_evaluate \
  '{"lease_token":"<token>","function":"() => document.title"}'
mcpbundles local call browser-fleet fleet_release '{"lease_token":"<token>"}'
```

Also: `fleet_snapshot`, `fleet_click`, `fleet_status`, **`fleet_solve_captcha`** (CapSolver reCAPTCHA v2), `fleet_wait`, …

### CAPTCHA / Cloudflare (archive scripts)

Vault scripts use [`scripts/fleet_challenges.py`](../scripts/fleet_challenges.py) after `fleet_navigate`:

| Layer | Tool | When |
|-------|------|------|
| Cloudflare interstitial | Poll until “Just a moment” / “Verifying” text clears | Headed Chrome; **dedicated profile** keeps `cf_clearance` cookies between runs |
| Turnstile widget | CapSolver `AntiTurnstileTaskProxyLess` + token inject | `CAPSOLVER_API_KEY` or `BROWSER_FLEET_CAPSOLVER_API_KEY` (same as browser-fleet) |
| Managed challenge (no widget, e.g. e-newspaper) | CapSolver `AntiCloudflareTask` → `fleet_set_cookies` (`cf_clearance`) | Also **`CAPSOLVER_CLOUDFLARE_PROXY`** (sticky); see `fleet_challenges.py` + [e-newspaper-cloudflare.md](e-newspaper-cloudflare.md) |
| reCAPTCHA v2 | `mcpbundles local call browser-fleet fleet_solve_captcha` | Site exposes `data-sitekey` / anchor iframe |

`Browser.navigate()` / `Browser.read(..., settle=True)` in [`scripts/fleet_browser.py`](../scripts/fleet_browser.py) calls `settle_page()` by default.

**Hard IP blocks** (e.g. Gallica “you have been blocked” with no widget) still stop the run; use a **per-site profile** (`gallica`, `enewspaper`, `bar`, …) and pace—not curl bypass.

**Wrapper (when HTTP 9477 is reachable — often same embedded backend):**

```bash
/Users/tonylewis/Documents/Projects/firstmate/bin/fm-browser-fleet.sh acquire --owner my-task --profile family-tree
/Users/tonylewis/Documents/Projects/firstmate/bin/fm-browser-fleet.sh navigate --lease "$TOKEN" --url '…'
/Users/tonylewis/Documents/Projects/firstmate/bin/fm-browser-fleet.sh evaluate --lease "$TOKEN" --function '() => …'
```

One tool invocation per shell command when using MCP; JSON payloads for `local call` are a single quoted argument.

## Named Chrome profiles

| Profile | Use |
|---------|-----|
| **`familysearch`** | FamilySearch login; **indexed record search UI (WAF fallback)** for any `records` query; centre-restricted images; Bearer harvest for catalog/`fetch`. See [policy § Indexed record search](../policies/familysearch-session-harvest.md#indexed-record-search-browser). |
| **`family-tree`** | IRDC (`archive.irdc.ir`), RA.EE / SAAGA, other vault harvests using fleet relay. |

Profiles live under `~/.browser-fleet/profiles/named/`. Log in once per site in the headed window when `check` or auth probes fail.

## Vault workflows (by project)

| Task | Entry |
|------|--------|
| **FamilySearch / BL CLI tokens** | [policies/platform-sessions.md](../policies/platform-sessions.md) → `projects/platform_sessions/runner/`; entrypoints `scripts/fs_session_env.sh`, `scripts/bl_session_env.sh`. Bearer verify — cookie-only platform `fetch` is unreliable for FS. |
| **FamilySearch indexed record search** | **`fs_search.py records` first**; if personas times out → profile **`familysearch`**, `fleet_navigate` → `/en/search/record/results?…` (mirror `q.*`; [Record-type facets](../policies/familysearch-session-harvest.md#record-type-facets) when needed). |
| **Profile logged out / stale** | On an **active lease**: `login_via_fleet` via `familysearch_session_fleet.py` + `.env`. Otherwise `scripts/fs_session_env.sh --login --check` (no second acquire on busy profile). |
| **HTTP :9477 up only** | `scripts/fs_search.py token-fleet --write --check` |
| **IRDC press archive** | [projects/irdc_harvest/](../projects/irdc_harvest/) → `irdc_search.py token-mint --acquire --check` |
| **RA.EE SAAGA** | [projects/ra_harvest/](../projects/ra_harvest/) → `saaga_harvest.py` with `runner/.ra_lease` |
| **Picofile / shop pages** | MCPBundles **Hub** browser (`mcpbundles call browser-* --server browser`) — see [AGENTS.md](../AGENTS.md) Browser table |
| **Gated Persian PDF hosts** (Ketabnak, Dehlinks, …) | Profile **`family-tree`**, policy [browser-fleet-vault.md](../policies/browser-fleet-vault.md) — not T3 `preview_*` |

Fleet relay pattern: lease a tab, `fetch(url, { credentials: 'include' })` inside `fleet_evaluate`, or navigate and scrape. Store **lease files** under project `runner/` (gitignored), not cookies in git.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|----------------|-----|
| `mcpbundles local call browser-fleet` timeout | MCP disconnected | Re-enable browser-fleet in MCPBundles; restart Desktop if needed |
| `curl :9477` connection refused, MCP works | Embedded fleet only | Ignore curl; keep using `local call` |
| `browser-fleet acquire failed — serve on 9477?` (IRDC script) | No API at 9477 | Start Desktop (embedded) **or** run standalone `browser-fleet serve` per upstream README |
| `fm-browser-fleet.sh serve` exits 0 immediately | Serve not used in embedded setup | Use MCP path instead |
| Login form not filled (FamilySearch) | Wrong URL or React form | Use `https://www.familysearch.org/auth/familysearch/login?lang=en` + `requestSubmit()` evaluate — see familysearch policy |
| `fs_search.py records` timeout (90s) / personas 403 | WAF on indexed search API | **browser-fleet** record search UI with same `q.*` params; confirm tab signed in; fix **`f.recordType`** if hits are wrong event type |
| `fs_search.py image` / `fetch` 403 with valid `check` | FSC-only film or CDN rate limit | See policy **FS blocking matrix**; stop bulk fetch; fleet relay |
| `token-fleet` connection refused | Embedded fleet | `eval "$(scripts/fs_session_env.sh)"` instead |

## Security

- Never commit `.env`, lease files, `FS_BEARER_TOKEN` refreshes (unless explicitly requested), or Cookie headers.
- Do not paste site passwords in chat; use repo `.env` or `request_secret`.

## Upstream

- browser-fleet README: `mcp_bundles/internal_github_repos/browser-fleet/README.md`
- firstmate captain notes: `firstmate/data/captain.md` (port policy, `fm-browser-fleet.sh`)
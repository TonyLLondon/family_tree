# e-newspaperarchives.ch — Cloudflare bypass options

Working memo (30 December 2026). Portal: Veridian stack (`scripts/enewspaper_search.py`, profile **`enewspaper`**).

## What blocks us

The site serves a **Cloudflare managed challenge** (“Performing security verification”):

- Scripts: `cdn-cgi/challenge-platform/...` + `challenges.cloudflare.com/turnstile/.../api.js`
- Hidden field: `input[name="cf-turnstile-response"]`
- **Turnstile widget never mounts** in fleet Chrome (empty `<div>` under the response input). Passive wait + `fleet_focus` does not clear it within 60s.
- DIGAR (`dea.digar.ee`) uses the same Veridian stack but a **lighter** Cloudflare policy; `digar_search.py` works today.

So this is not a selector bug in `_veridian.py` — the challenge expects either a trusted browser fingerprint or a **`cf_clearance`** cookie obtained elsewhere.

## Automatable routes (in policy order)

| Route | Requirement | Vault hook |
|--------|-------------|------------|
| **1. Profile cookie** | One successful clearance stored under `~/.browser-fleet/profiles/named/enewspaper` | After clearance, `enewspaper_search.py check` should report `"cf_clearance": true`; searches reuse the cookie |
| **2. CapSolver AntiCloudflareTask** | `CAPSOLVER_API_KEY` + **sticky/static proxy** (`CAPSOLVER_CLOUDFLARE_PROXY`) | `fleet_challenges.settle_page(..., anticf_host="e-newspaperarchives.ch")` fetches challenge HTML, solves via API, injects cookies with `fleet_set_cookies`, reloads |
| **3. CapSolver Turnstile** | Visible `data-sitekey` on page | Not available today — widget does not render under CDP |
| **4. Headed focus + patience** | Sometimes helps on other hosts | Implemented (`fleet_focus` in settle); **insufficient** for e-newspaper alone |

MCPBundles can inject CapSolver key from SSM (`/mcp-bundle/fma-harvest/capsolver_api_key`); the agent shell may not have it unless the launcher exports it.

## Operational flow

1. Run `.venv/bin/python scripts/enewspaper_search.py check` — read `cf_clearance`, `managed_challenge`, env flags.
2. If blocked and CapSolver + proxy are set, run `search` (home warmup + anticf settle runs automatically).
3. If still blocked, stop per [automated-source-access.md](../policies/automated-source-access.md) — do not rotate proxies or hammer the host.

## Alternative evidence (same research questions)

When e-newspaper stays blocked, prefer other approved vault routes for Swiss / continental press:

- **Le Temps** — `letemps_search.py` (French Switzerland).
- **Scriptorium** (BCU Lausanne) — `scriptorium_search.py` for Romandie titles.
- **Gallica / RERO** — French papers that also covered Swiss topics.
- **Named title at another library** — queue row if only e-newspaper holds the run.

## Default vault stance (Dec 2026)

**Do not rely on CapSolver + residential proxy** for e-newspaper. Use **`check`** to see whether profile `enewspaper` already has `cf_clearance`; if not, route Swiss newspaper work through **Le Temps** and **Scriptorium** ([swiss-press-stump-2026.md](swiss-press-stump-2026.md), corpus [letemps-jdg-1909-stump-articles](../sources/corpus/letemps-jdg-1909-stump-articles/reference.md)).

Optional escape hatch only: `scripts/export_cloudflare_solver_env.sh` + `warmup` if ops later approves a CapSolver-compatible static proxy.

## Open gaps

- Store a Bright Data or other **static** residential proxy user/password in SSM formatted for CapSolver `host:port:user:pass`, or add `CAPSOLVER_CLOUDFLARE_PROXY` to MCPBundles launcher env.
- Whether a one-time clearance in headed fleet Chrome persists — re-run `check` after a visible challenge completes in profile `enewspaper`.
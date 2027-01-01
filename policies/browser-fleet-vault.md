---
slug: browser-fleet-vault
status: approved
---

# browser-fleet for vault browser work

For this repository, **browser work means browser-fleet** (headed Chrome via MCPBundles local MCP), not the Cursor/T3 **`preview_*`** tools and not Playwright headless or macOS `open`.

Guide: [research/browser-fleet.md](../research/browser-fleet.md).

## When to use browser-fleet

| Situation | Tooling |
|-----------|---------|
| Paywalled or bot-checked PDF hosts (Ketabnak, Dehlinks, Persian shop sites) | `fleet_acquire` → `fleet_navigate` → `fleet_snapshot` / `fleet_evaluate` → download |
| FamilySearch session, **indexed record search (WAF fallback)**, centre images | Profile **`familysearch`** — [familysearch-session-harvest.md](familysearch-session-harvest.md) (try `records` CLI first; fleet UI when personas stalls; match `q.*` + `f.recordType` as needed) |
| IRDC, RA.EE SAAGA, other authenticated harvest runners | Profile **`family-tree`** — project `runner/` lease files |
| Picofile and similar gated Iranian file lockers | MCPBundles **Hub** browser (`mcpbundles call browser-* --server browser`) per [AGENTS.md](../AGENTS.md) |
| Historical web snapshots | MCPBundles **`internet-archive`** Wayback tools — not browser-fleet |
| Internet Archive book catalog / OCR | MCPBundles **`internet-archive`** metadata and fulltext search |

## Procedure (agents)

1. **`mcpbundles local call browser-fleet fleet_doctor`** — if `ok: true`, continue; do not restart Desktop when doctor passes.
2. **`fleet_acquire`** — one stable `owner` string per task (e.g. `family-tree-jolfa-pdf`). Use **`profile: "family-tree"`** for general vault acquisition unless the site needs **`familysearch`**. For a **blank anonymous slot** (no named-profile cookies), **omit `profile`** on acquire.
3. **Login automation** — default is acquire/navigate/snapshot only. **Exception:** FamilySearch **indexed record search (browser fallback)** or stale **`familysearch`** tabs require **`login_via_fleet`** on the active lease (`.env`; see [familysearch-session-harvest.md § Indexed record search](familysearch-session-harvest.md#indexed-record-search-browser)). Do not run a second acquire on **`familysearch`** while a lease is held. IRDC/RA runners use profile **`family-tree`** per their policies.
4. **`fleet_navigate`** with `wait_until: "load"` on slow hosts (avoid `networkidle` unless needed). Then **`fleet_snapshot`** before click/type.
5. **Downloads:** save to Chrome Downloads, then **move** (do not delete) into `manual/` and file per [AGENTS.md](../AGENTS.md) (`manual/` inbox) and [source-acquisition.md](source-acquisition.md).
6. **`fleet_release`** when the browse pass ends (same task may re-acquire with the same `owner` next turn). If `local call` MCP times out after a long navigate, run **`fleet_doctor`**; re-acquire with the same `owner` or restart the browser-fleet MCP connection in Desktop if doctor fails.

Vault scripts using `scripts/fleet_browser.py` **Browser** take an exclusive **per-profile** file lock (`~/.cache/family_tree/fleet_locks/<profile>.lock`) for the whole acquire→release span so two concurrent runs on the same profile (e.g. two threads on **`bna`**) queue instead of invalidating each other's lease (`unknown_lease`) and breaking paced spacing.

One MCP tool per shell command. JSON payload is a single quoted argument to `local call`.

## Do not use for this vault

- **T3 / `preview_open` / `preview_navigate`** in Cursor harness — wrong browser; user-directed work uses **browser-fleet**.
- **`mcpbundles_prod` Hub browser** as the default — reserve for Picofile/table in AGENTS.md unless browser-fleet cannot reach the host.

## Security

Do not commit lease tokens, cookies, or checkout passwords. Use repo `.env` or fleet profile logins already on disk; never paste passwords into chat.
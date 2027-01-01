---
slug: familysearch-session-harvest
status: approved
---

# FamilySearch session harvest

Limits and refusals are set by [automated-source-access](automated-source-access.md). Where this page differs, that policy applies.

> **Paced use only.** Follow the FamilySearch limits in [automated-source-access.md](automated-source-access.md) before any step below.

Refresh the CLI bearer token used by `scripts/fs_search.py` without pasting secrets into chat or committing passwords.

## What the CLI needs

FamilySearch HTTP APIs expect the **`fssessionid`** cookie value as a Bearer token (stored in `scripts/fs_search.py` as `FS_BEARER_TOKEN`). Catalog, film lists, **`fetch`**, **`browse`**, record **`detail`**, and many civil-register **`image`** downloads use that token. Tokens expire; refresh before a long harvest pass.

**Indexed record *search* (two layers):**

1. **Which channel** — `fs_search.py records` calls `…/service/search/hr/v2/personas`. **Try the CLI first** when the session is fresh. That endpoint is often **WAF-blocked** from the shell (90s stall or **403** “security service”) even when catalog/`fetch`/`detail` work. On timeout or personas **403**, switch to **browser-fleet** on profile **`familysearch`** — [Indexed record search (browser fallback)](#indexed-record-search-browser). The fallback applies to **any** indexed query (birth, marriage, death, census, collection-scoped name search, etc.), not one event type. Do **not** treat CLI timeout as “zero hits” or send the user to search manually outside the vault browser.
2. **Query shape** — marriage vs birth vs death is **orthogonal to WAF**. Use the right **record-type facet** in the UI and matching date/place/spouse fields in CLI or URL. See [Record-type facets](#record-type-facets) below.

## Which tool (agents)

| Task | Tool | Session |
|------|------|---------|
| Catalog, `films`, `browse`, `fetch` DGS, `discover` | `fs_search.py` CLI | `eval "$(scripts/fs_session_env.sh)"` |
| Record `detail`, `image` (when not CDN-blocked) | `fs_search.py` CLI | Same Bearer |
| **Indexed record search** (`records`, any event type / collection) | **`fs_search.py records` first**; on personas **timeout / 403** → **browser-fleet** → FS **Record Search** UI | CLI: `eval "$(scripts/fs_session_env.sh)"`. UI fallback: profile **`familysearch`**, **signed in** (see below) |
| Session refresh / export Bearer | `fs_session_env.sh` or harvest on **`familysearch`** | `.env` login — never paste passwords in chat |
| Centre-gated register images | browser-fleet `fleet_evaluate` + `credentials: 'include'` | Same profile; see **Image access** |

One **`mcpbundles local call browser-fleet …`** per shell command ([`browser-fleet-vault.md`](browser-fleet-vault.md)).

## Credentials (one place)

| Store | Contents |
|-------|----------|
| Repo root **`.env`** (gitignored) | `FS_USERNAME`, `FS_PASSWORD` — copy from [`.env.example`](../.env.example) |
| **`scripts/fs_search.py`** | `FS_BEARER_TOKEN` — placeholder in git; optional local refresh |
| **`FS_SESSION_BEARER`** (shell env) | **Preferred for agents:** live `fssessionid` from fleet; `fs_search.py` reads env before `FS_BEARER_TOKEN` |
| **`/tmp/fs-lease.txt`** | Latest fleet lease when using `fs_session_env.py` / `token-fleet` |

Never commit `.env`, lease files, or chat logs that contain credentials. Do not print usernames or passwords in thread replies or script stdout. AI threads use `.env` on disk or `request_secret`; they do not ask the user to paste a password in chat.

## Prerequisites

Same stack as the repo browser-fleet guide: [research/browser-fleet.md](../research/browser-fleet.md). Run `mcpbundles local call browser-fleet fleet_doctor`; when it passes, run `scripts/fs_session_harvest.py` — **no MCPBundles restart**.

## Browser (required for login)

Use **browser-fleet** with the named Chrome profile **`familysearch`** (`~/.browser-fleet/profiles/named/familysearch`). On this Mac call tools via **MCPBundles local MCP** (`mcpbundles local call browser-fleet …`), not Cursor preview tools or Playwright.

1. **`fleet_acquire`** — `profile: "familysearch"`, distinct `owner` string per task.
2. **`fleet_navigate`** — open the **FamilySearch-hosted** sign-in URL (see below). Do not start on `ident.familysearch.org` alone; marketing pages often block or bounce fleet navigation.
3. **`fleet_evaluate`** — fill the login form (React-safe `input`/`change`, then **Sign in** button click). Plain `.value =` or fleet `type` often fails.
4. **`fleet_evaluate`** — read `fssessionid` from `document.cookie`, then verify with **`Authorization: Bearer <fssessionid>`** on `GET …/platform/users/current`. **Do not** treat `fetch(…, { credentials: 'include' })` alone as proof of login — it often returns **401** even when the Bearer token is valid (see `projects/platform_sessions/runner/familysearch_session_fleet.py`).
5. Export token → `FS_SESSION_BEARER` (`fs_session_env.sh`) or `FS_BEARER_TOKEN` (`fs_session_harvest.py` / `token-fleet --write`).
6. **`fleet_release`** when finished (unless `--keep-lease` for image relay).

**Sign-in URL that works:**

`https://www.familysearch.org/auth/familysearch/login?lang=en`

After login, the tab should land on the member portal; `scripts/fs_search.py check` should print the account display name.

### Login evaluate snippet (reference)

The harvest script embeds this pattern: set the native input value descriptor, dispatch `input` and `change`, then `requestSubmit()` on the first `form`. Fields: `input[name=username]`, `input[type=password]`.

### If the profile is already signed in (preferred)

Use **`scripts/fs_session_env.sh`** — works with **embedded** fleet (no HTTP `:9477`):

```bash
eval "$(scripts/fs_session_env.sh)"
.venv/bin/python scripts/fs_search.py check
# optional one-shot:
scripts/fs_session_env.sh --check
```

`token-fleet --write` only when **`curl -s http://127.0.0.1:9477/v1/status`** returns JSON (standalone serve). Otherwise embedded MCP + `fs_session_env` only.

See [research/browser-fleet.md](../research/browser-fleet.md).

## Indexed record search (browser)

**WAF fallback only.** Use when you already ran (or attempted) **`fs_search.py records`** with the same query and personas **timed out** or returned **403** — see blocking matrix. Applies equally to baptism, marriage, burial, census-style, and other indexed searches.

Build the UI URL from the same parameters the CLI would send (`q.surname`, `q.givenName`, `q.birthLikeDate.*`, `q.marriageLikeDate.*`, `q.spouseSurname`, `q.collectionId`, … — see `_build_records_params` in `scripts/fs_search.py`). Add UI **record-type** facets per [Record-type facets](#record-type-facets); the CLI’s `--event-type` does **not** substitute for `f.recordType` on birth/marriage/death disambiguation.

### Procedure

1. **`fleet_doctor`** — continue when `ok: true`.
2. **`fleet_acquire`** — `profile: "familysearch"`, unique `owner` (e.g. `family-tree-fs-indexed-search`).
3. **Confirm login in the tab** — not merely “portal loads”. Run in-tab Bearer check (`projects/platform_sessions/runner/familysearch_session_fleet.py` → `AUTH_WITH_BEARER_JS`) or open record search: if the UI shows **“sign in to see all available results”** or a broad name search stays at **(0)** while signed-in accounts would show hits, the session is **logged out**.
4. **Re-login on the active lease** (profile may already be leased — do **not** run `fs_session_env.sh --login` in parallel; it will fail with `profile_busy`):
   - From repo: `.venv/bin/python` with `login_via_fleet(lease, FS_USERNAME, FS_PASSWORD)` from `familysearch_session_fleet.py` after `load_dotenv()` — credentials only from **`.env`**; never print them.
   - Or logout → `auth/familysearch/login` → form fill via fleet evaluate (policy login snippet).
5. **`fleet_navigate`** to **Historical Record Search** results, e.g.  
   `https://www.familysearch.org/en/search/record/results?` + `q.*` params (and `f.recordType=…` when limiting to one vital event — see below).
6. **`fleet_evaluate`** after ~3–5s — read **Historical Record Search Results (N)** or **No Results Found**; for a sample of hits, scrape persona id / event type from the card text. **Do not** put live `familysearch.org` URLs on `people/` / `stories/` — file outcomes in `sources/corpus/<slug>/reference.md` ([`AGENTS.md`](../AGENTS.md)).
7. **`fleet_release`** when done (unless `--keep-lease` for a follow-on image relay).

### Record-type facets

| Concern | Guidance |
|---------|----------|
| **WAF / tool** | Personas API blocked → browser UI with the **same** name/place/date/collection params you would pass to CLI. |
| **Event type** | In **Record Search UI**, filter with **`f.recordType`**: **`0` = birth or baptism, `1` = marriage, `2` = death or burial, `3` = census, `4` = immigration** (tested on the search service, 31 December 2026; earlier notes that give `3` as marriage are wrong). Without the right facet, spouse- or parent-based queries often return the wrong fact type (e.g. **births** instead of matrimonios). |
| **CLI `--event-type`** | Sets **collection category** (`f.collectionType`), not birth vs marriage within vital records — do not assume it matches UI `f.recordType`. |
| **CLI `--record-type`** | Sets **`f.recordType`** on personas when the API accepts it (aliases: `birth`, `death`, `marriage`, `burial`, `census`, `immigration`; e.g. `--record-type marriage` → `1`). Use with spouse/parent filters so CLI and UI queries align. |
| **Negative (0)** | Only when **signed in** and facets/fields match the research question — then document as coverage/indexing, same as a working CLI **0**. |

### Evidence

- Example bundle: [`sources/corpus/francisco-perez-soraida-fs-indexed-search-2026/`](../sources/corpus/francisco-perez-soraida-fs-indexed-search-2026/reference.md).
- Cross-check register **inverted indexes** on DGS with `fetch` when available; indexed UI and film index are complementary.

## Repeatable refresh

From repo root (MCPBundles signed in; browser-fleet MCP connected):

```bash
scripts/fs_session_env.sh --check              # signed-in profile → env only (no git write)
# if that fails (logged out or stale cookie):
scripts/fs_session_env.sh --login --check      # logout + .env login + export + check
# or write into fs_search.py:
.venv/bin/python scripts/fs_session_harvest.py
.venv/bin/python scripts/fs_search.py check
```

`fs_session_harvest.py` options: `--no-write`, `--keep-lease`. **`fs_session_env.py`**: `--keep-lease` for a follow-on fleet relay in the same tab.

## FS blocking matrix (agents)

| Symptom | Layer | Meaning | Next step |
|---------|--------|---------|-----------|
| **`check` → 401** | API auth | No valid Bearer (placeholder token or expired `FS_SESSION_BEARER`) | `fs_session_env.sh --check` or harvest login |
| **`records` / `detail` OK, `fetch`/`image` → 403** | Image CDN | Session may be fine; DeepZoom download path blocked, rate-limited, or **FSC-only** | **Stop** bulk `fetch` loops. ≤10 images, refresh env, then **fleet relay** or corpus index only |
| **403 + “FamilySearch Center” warning** | Policy / film | **Expected** at home for some parish films | No retry and no relay. Add it to [`queue.yaml`](../sources/acquisition/queue.yaml), cite the indexed `detail`, and carry on ([Items held on site](automated-source-access.md#items-held-on-site)) |
| **`/search/film/…` shows frame count, no scan; `ark:/61903/3:1:…` → “Image Restricted”** | Custodian / FSC | Film **shell** at home ≠ readable pixels | Do **not** count as “home sweep done”. Add it to [`queue.yaml`](../sources/acquisition/queue.yaml), cite the indexed `detail`, and carry on ([Items held on site](automated-source-access.md#items-held-on-site)) |
| **`token-fleet` → connection refused :9477** | Tooling | Embedded fleet; not an auth failure | Use **`fs_session_env`**, not HTTP harvest |
| **`harvest.py` → not authenticated after login** | Login automation | React form, 2FA, or `.env` credentials | Headed **`familysearch`** profile: `…/en/auth/logout`, sign in on `auth/familysearch/login`, then **`fs_session_env --check`** |
| **Portal shows name, cookie exists, tab `fetch` with credentials only → 401** | Verification bug / stale token | Cookie-only platform fetch is **not** a valid check | Use **`Authorization: Bearer <fssessionid>`** (see `projects/platform_sessions/runner/familysearch_session_fleet.py`) or `fs_session_env.sh --check` |
| **Bearer check → 401 after logout/login** | Stale or expired `fssessionid` | Real auth failure | `fs_session_env.sh --login --check`; complete 2FA in headed Chrome if prompted |
| **`records` → timeout (90s) on `…/hr/v2/personas`** | WAF / bot protection | Edge may **stall** the connection (no JSON) or return **403** “security service” (**errorCode 15**) | **Not** a negative search. Switch to [Indexed record search (browser)](#indexed-record-search-browser). **`films` + `fetch`** may still work |
| **Record Search UI → (0) + “sign in to see…”** | Logged-out tab | Guest UI shows **0** results | **`login_via_fleet`** on current lease (`.env`); re-run search |
| **Record Search UI → many hits, wrong fact type** (e.g. all Birth) | Query shape | Missing or wrong **`f.recordType`** (or marriage/birth date fields) | Re-navigate with correct facet + event dates — independent of WAF |
| **Record Search UI → (0)**, signed in, facets/fields correct | Coverage / indexing | Legitimate negative for that collection + query | Document in corpus; align with DGS index if present |
| **`fs_search.py records` → 0 hits** (when CLI works) | Coverage | Same as UI **(0)** with same params | Local film index, civil wishlist — don’t retry `fetch` |
| **Many `fetch` 403 after earlier OK** | Abuse / expiry | CDN cut mid-batch | New `fs_session_env`; smaller batches with pauses; use November **probe JPEGs** offline |
| **`unknown_lease` / `released_by_owner` on stderr** | Fleet lease | A **stale `/tmp/fs-lease.txt`** or a second script **`fleet_release`**’d while something else still sent `X-Lease-Token` | Ignore for **`records`/`browse`** if `check` and results succeed; one `eval "$(scripts/fs_session_env.sh)"` per shell; use **`--keep-lease`** only for chained `token-fleet` / relay work |
| **`records` → HTTP 429** | Rate / terms | Refusal | Pause 10 minutes, then carry on paced ([automated-source-access](automated-source-access.md#familysearch)) |

### Chile / DGS harvest discipline

1. `fs_session_env.sh --check` before any `fetch dgs:…` pass.
2. Batch **≤10** frames; **exit batch on first 403** and switch to relay or offline probes ([`parral-matrimonio-index-dgs-map-2026`](../sources/corpus/parral-matrimonio-index-dgs-map-2026/reference.md)).
3. Prefer **`detail` + `reference.md`** for evidence; images when class is **open indexed civil**, not centre-only.

## Verification

| Check | Meaning |
|-------|---------|
| `fs_search.py check` | `platform/users/current` returns the logged-in name |
| `fs_search.py detail <id>` | Indexed record JSON loads |
| `fs_search.py image <id> -o …` | See **Image access** below |

## Image access

| Class | CLI behaviour |
|-------|----------------|
| **Open indexed civil** (e.g. many Chile deaths) | `image` / `fetch` with Bearer token at high width (e.g. 3000px); file into `sources/corpus/<slug>/images/` and link from `reference.md`. |
| **FamilySearch Center / affiliate only** | `fs_search.py` warns and `image` returns **403** even with a valid session. Do not fetch it another way. Add it to [`queue.yaml`](../sources/acquisition/queue.yaml), cite the indexed `detail`, and carry on ([Items held on site](automated-source-access.md#items-held-on-site)). |

Indexed text alone is not enough when handwriting matters; prefer a legible image in the corpus. If only the index is available, capture it in `reference.md` and leave the register image as a wishlist item.

## Git and deploy

Refreshing `FS_BEARER_TOKEN` is **local working state**. Do not commit token updates unless the user explicitly asks to share a refreshed token in the repo (private clone). Never push passwords or lease secrets.

## Related vault rules

- Implementation hub: [`projects/platform_sessions/`](../projects/platform_sessions/AGENTS.md) (`runner/` + per-provider `AGENTS.md`).
- Reader-facing pages cite **corpus** references, not live FamilySearch URLs ([`AGENTS.md`](../AGENTS.md)).
- Primary register text beats indexes ([`evidence-over-files.md`](evidence-over-files.md)).
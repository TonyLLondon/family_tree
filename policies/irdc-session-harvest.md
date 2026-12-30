---
slug: irdc-session-harvest
status: approved
---

# IRDC session harvest

Sign in to the Iran Press Archive (`https://archive.irdc.ir/`) and harvest search hits, OCR, and page images without pasting secrets into chat or committing passwords.

## What the CLI needs

`scripts/irdc_search.py` (shim to `projects/irdc_harvest/runner/irdc_search.py`) calls IRDC BFF endpoints under `/api/bff/`. Page images and full OCR need a signed-in session. The session lives in HttpOnly cookies (`ravi_token`); JavaScript on the page cannot read them.

## Credentials (one place)

| Store | Contents |
|-------|----------|
| Repo root **`.env`** (gitignored) | `IRDC_USERNAME`, `IRDC_PASSWORD` — copy from [`.env.example`](../.env.example) |
| **`projects/irdc_harvest/runner/.irdc_lease`** | Latest browser-fleet lease token |
| **`projects/irdc_harvest/runner/.irdc_cookies`** | Optional manual Cookie header for HTTP mode |

Never commit `.env`, lease files, cookie headers, or chat logs that contain credentials. Do not print usernames or passwords in thread replies or script stdout.

## Browser (required for login)

Use **browser-fleet** with named Chrome profile **`irdc`** (its own, so it can run beside NLI and other browser jobs). Call tools via **MCPBundles local MCP** (`mcpbundles local call browser-fleet …`), not Cursor preview tools. Port **9477** is optional and often down in embedded mode; the harvest script uses MCP, not HTTP `:9477`.

1. **`fleet_doctor`**
2. **`scripts/irdc_search.py login --check`** — acquire profile `irdc`, open `https://archive.irdc.ir/en/login` if `/api/bff/auth/user` is 401, fill `input[name=login]` and `input[name=password]`, click **Sign in**, then verify `auth/user`.
3. Run `search`, `record`, or `batch-priority`. Each API call is relayed through the leased tab with `credentials: "include"`.
4. **`fleet_release`** when the harvest pass ends.

`make irdc-check` runs `login --check`.

## Repeatable refresh

```bash
.venv/bin/python scripts/irdc_search.py login --check
.venv/bin/python scripts/irdc_search.py search -q استمپ --all-pages
.venv/bin/python scripts/irdc_search.py record --id <recordId>
```

If login fails, confirm `.env` keys, then retry. Complete any headed challenge in the `irdc` Chrome window if IRDC shows one.

## Rate limits

HTTP **429** means too many requests. The CLI retries ordinary rate limits with backoff. If the body code is `person_check_required`, stop. Open `https://archive.irdc.ir/en/panel/account/person-check` in the `family-tree` fleet profile, type the six digits from the picture, then retry. Do not run broad all-pages searches such as bare `ایران نو` (thousands of hits). Prefer a name or phrase query. Use `--sleep 2` or slower on long OCR scans.

## Image access

Logged-in file lists can return `can_view_files: true`. Download page images through the harvest `record` command and file cited pages into `sources/corpus/<slug>/`. Machine OCR is a finding aid, not a published transcription.

## Related vault rules

- Playbook: [`projects/irdc_harvest/AGENTS.md`](../projects/irdc_harvest/AGENTS.md)
- Browser: [browser-fleet-vault.md](browser-fleet-vault.md)
- Reader-facing pages cite **corpus** references, not live IRDC URLs ([`AGENTS.md`](../AGENTS.md))

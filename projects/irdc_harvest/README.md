# IRDC harvest — Etienne Stump / اشتمپ

Local tooling for [archive.irdc.ir](https://archive.irdc.ir/) (Iran Press Archive): search, record metadata, per-page OCR, and IIIF images. Outputs feed [`sources/corpus/irdc-eshtomp-press-search-2026/`](../../sources/corpus/irdc-eshtomp-press-search-2026/) and [`people/etienne-stump.md`](../../people/etienne-stump.md).

## Auth (no Keychain, no superuser)

IRDC’s session lives in **HttpOnly** cookies (`ravi_token`). JavaScript on the page cannot read them; that is normal.

**Use browser-fleet relay** — the harvest script sends each API call through a leased Chrome tab (`fetch(..., { credentials: "include" })`). You only store a **lease token** in `runner/.irdc_lease`, not the secret cookie.

```bash
# Fleet — see research/browser-fleet.md (embedded MCP via MCPBundles is usual; standalone serve only if 9477 HTTP is down)
mcpbundles local call browser-fleet fleet_doctor

.venv/bin/python projects/irdc_harvest/runner/irdc_search.py token-mint --acquire --check
```

If `token-mint` says serve on 9477 is missing: start MCPBundles Desktop (embedded fleet) or see [research/browser-fleet.md](../../research/browser-fleet.md).

Log in once in the **`family-tree`** profile Chrome window if `check` fails.

**Do not use automated cookie decryption** (`pycookiecheat` / `browser_cookie3`) on the fleet profile: macOS will nag for **Keychain “Chrome Safe Storage”** access, and newer Chrome often still yields an empty `ravi_token`. The script no longer does this unless you pass `token-mint --try-keychain` (not recommended).

**Optional HTTP mode (manual):** DevTools → Network → any `/api/bff/` request → copy `Cookie` header into `runner/.irdc_cookies` if you want `httpx` without per-request fleet relay. Paste only; never commit.

Never commit `.irdc_lease`, `.irdc_cookies`, `.irdc_session.json`, or `runner/out/`.

## Commands

```bash
# Verify login
.venv/bin/python projects/irdc_harvest/runner/irdc_search.py check

# Search اشتمپ (all pages) → runner/out/search-eshtomp.json
.venv/bin/python projects/irdc_harvest/runner/irdc_search.py search -q اشتمپ --all-pages

# One record: JSON + OCR per page + JPEGs
.venv/bin/python projects/irdc_harvest/runner/irdc_search.py record \
  --id 01M5EM144KDJNF07Q75CG4EJ39

# Priority IDs from the 2026 index (estate notices, boundaries, Mahmoudieh)
.venv/bin/python projects/irdc_harvest/runner/irdc_search.py batch-priority
```

## API notes (discovered Dec 2026)

| Endpoint | Role |
|----------|------|
| `GET /api/bff/search?q=&page=&per_page=&sort=relevance&direction=desc` | Search; use **without** `mode=all` (that mode returned 0 hits). |
| `GET /api/bff/content-items/{id}` | Record summary |
| `GET /api/bff/content-items/{id}/files` | Pages; `meta.reader.ocr_file` → OCR id |
| `GET /api/bff/files/{ocrId}/ocr-words` | Flat `blocks[]` with `text` + `words` |
| `GET /api/bff/auth/user` | Login check |
| IIIF URLs on file `thumbnail_url` / `meta.reader.iiif_service` | Images; `?cap=` query required |

Machine OCR is a **finding aid**, not a vault transcription. Fold cleaned text into corpus `reference.md` / `translation.en.md` by hand.
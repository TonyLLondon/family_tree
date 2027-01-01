# Agent guide — `family_tree`

## Canonical data

| Asset | Role |
|-------|------|
| `family-tree.json` | **Single source of truth** for structured tree (web app). **Schema 2:** topology + rich optional fields (vitals, `alsoKnownAs`, `personPage`, `birthLinkStatus`, etc.). **Master workflow:** edit JSON for topology and published vitals; `people/*.md` (`treeId`) may fill empty JSON fields via `scripts/sync_family_tree_json.py`. Sync does not overwrite a JSON vital that is already set, and does not move parents. Validate: `scripts/validate_family_tree_json.py` and `scripts/validate_vault_identity.py`. |
| `people/*.md` | One file per person; YAML frontmatter + prose + links. Planning: `ancestor-coverage-list.md`, `person-pages-extension-plan.md`. |
| `ancestor-tracker.md` | **Ahnentafel ancestor chart** rooted at Archer/Sloan Lewis. Tracks every known direct-ancestor slot using standard genealogical numbering (father = 2n, mother = 2n+1). Generated from the JSON ancestor walk by `scripts/generate_ancestor_tracker.py`. Dead-end commentary and research notes stay hand-kept. Unconfirmed parent links are marked 🔗⚠. See **Research approach** below. |
| `web/` | **Family history site** (Next.js): static browsing for `index.md`, `people/`, `stories/`, `topics/`, `sources/`, corpus indexes, `research/`, `manual/`; **`/chart`** ancestor fan from `family-tree.json`; **`/files/...`** serves `media/`, `sources/corpus/`, and `family-tree.json` (local dev: filesystem read; Vercel: static CDN via prebuild copy to `public/files/`). A person page's **`portrait:`** front matter names their chart + sidebar image (repo-relative); optional **`portrait_note:`** says what the picture is when it is not a photograph or a likeness from life; **`web/photo-map.json`** holds only the hand-chosen crop (`focal`, `zoom`) per tree id. Residences go in `family-tree.json` as `residences: [{place, period}]`. Dev: `scripts/web_dev.sh start` ([local-dev-server](policies/local-dev-server.md)). **Before push:** `make preflight` from repo root (see **Deployment (Vercel)**). See `web/README.md`. |
| `projects/` | **Per-project operational folders.** Each is a self-contained workflow with its own `AGENTS.md` (playbook), `state.md` (live dashboard), `inbox/` (gitignored raw drops), `runner/` (scripts), `history/logs.md` (project changelog). Outputs land in canonical repo paths (`sources/corpus/`, `media/`, …). [`projects/ingest_source/`](projects/ingest_source/AGENTS.md) — source intake + transcription pipeline. [`projects/platform_sessions/`](projects/platform_sessions/AGENTS.md) — FamilySearch / BL (and future FMP) browser-fleet session harvest; search CLIs stay in `scripts/`. [`projects/irdc_harvest/`](projects/irdc_harvest/AGENTS.md) — Iran Press Archive login + harvest. [`projects/scriptorium/`](projects/scriptorium/AGENTS.md) — Scriptorium Vaud press search and page stitch. |
| `policies/` | **Approved operating policies.** One markdown file per policy: `policies/<slug>.md`. See **Policies** below. |

## Policies

Approved policies live in [`policies/`](policies/). Each policy has a **slug**; the file name is that slug plus `.md`.

| Slug | File | Role |
|------|------|------|
| `self-improving` | [policies/self-improving.md](policies/self-improving.md) | AI threads must propose policies; a proposal is unused until approved. |
| `published-tree-identity` | [policies/published-tree-identity.md](policies/published-tree-identity.md) | One published person, one JSON id, one page; never reuse an id. |
| `evidence-over-files` | [policies/evidence-over-files.md](policies/evidence-over-files.md) | A primary record beats JSON, YAML, tracker, and older pages. |
| `hypothesis-pages` | [policies/hypothesis-pages.md](policies/hypothesis-pages.md) | Unlinked research pages may exist without a `treeId`. |
| `generated-tracker` | [policies/generated-tracker.md](policies/generated-tracker.md) | `ancestor-tracker.md` is generated from JSON, not kept as a second tree. |
| `json-topology` | [policies/json-topology.md](policies/json-topology.md) | Parent, spouse, and child links live in JSON; YAML kin must match. |
| `json-vitals` | [policies/json-vitals.md](policies/json-vitals.md) | Published vitals live in JSON; YAML only fills blanks. |
| `generated-coverage` | [policies/generated-coverage.md](policies/generated-coverage.md) | Coverage list is the JSON ancestor walk, not the GEDCOM. |
| `identity-validator` | [policies/identity-validator.md](policies/identity-validator.md) | Vault check fails on identity, topology, vitals, tracker, or coverage drift. |
| `family-evidence` | [policies/family-evidence.md](policies/family-evidence.md) | One good family source settles a fact; no “only evidence” or “not yet checked” caveats; open questions are for readers. |
| `published-confidence` | [policies/published-confidence.md](policies/published-confidence.md) | JSON may hold an unconfirmed parent link; the mark must stay visible. |
| `platform-sessions` | [policies/platform-sessions.md](policies/platform-sessions.md) | Hub: `projects/platform_sessions/` + shims `scripts/*_session_*`; links per-provider session policies. |
| `familysearch-session-harvest` | [policies/familysearch-session-harvest.md](policies/familysearch-session-harvest.md) | FS bearer harvest; **which tool**: CLI for catalog/`fetch`, **browser-fleet** for indexed record search when `records` WAF-blocks; image rules. |
| `bl-catalogue-session-harvest` | [policies/bl-catalogue-session-harvest.md](policies/bl-catalogue-session-harvest.md) | Refresh `bl_search.py` Primo JWT via `.env` + browser-fleet profile `bl-catalogue`. |
| `irdc-session-harvest` | [policies/irdc-session-harvest.md](policies/irdc-session-harvest.md) | Sign in to IRDC via `.env` + browser-fleet profile `irdc`; harvest search, OCR, and page images. |
| `source-acquisition` | [policies/source-acquisition.md](policies/source-acquisition.md) | Private research vault: pursue and ingest sources; do not skip work on copyright/paywall labels alone. |
| `browser-fleet-vault` | [policies/browser-fleet-vault.md](policies/browser-fleet-vault.md) | Vault browser = `mcpbundles local call browser-fleet …`; not T3 `preview_*`. |
| `incremental-local-commits` | [policies/incremental-local-commits.md](policies/incremental-local-commits.md) | When user says commit as you go: local batches, no push/deploy prompts. |
| `no-commit-suggestions` | [policies/no-commit-suggestions.md](policies/no-commit-suggestions.md) | Never suggest, offer or ask about commits. |
| `local-dev-server` | [policies/local-dev-server.md](policies/local-dev-server.md) | Run the local site with `scripts/web_dev.sh` (own tmux session), never as an agent background task. |
| `acquisition-queue` | [policies/acquisition-queue.md](policies/acquisition-queue.md) | Start at `sources/acquisition/index.md`; queue is `queue.yaml`; agents verify corpus paths manually. |
| `page-capture-sufficient` | [policies/page-capture-sufficient.md](policies/page-capture-sufficient.md) | Target folio PNG(s) + corpus transcript satisfy acquisition; full PDF only when the row requires the whole work. |
| `pdf-corpus-handling` | [policies/pdf-corpus-handling.md](policies/pdf-corpus-handling.md) | Keep canonical PDF; OCRmyPDF searchable siblings + marker re-extract for image-only scans; register derivatives in `source.yaml`. |
| `foreign-primary-excerpts` | [policies/foreign-primary-excerpts.md](policies/foreign-primary-excerpts.md) | Whole foreign-language works: PNG + source-language transcription + English translation per cited passage; wire `reference.md` and people/topics. |
| `agent-next-steps` | [policies/agent-next-steps.md](policies/agent-next-steps.md) | **Proposed next steps** = agent tasks only; no user actions (visits, purchases, **`manual/` drops**, uploads, or **user lookups**). Agents run catalogs / searches and write results to the vault. **`research/` memo headings** (not chat closings): see that policy § Research memos. |
| `no-manual-handoff` | [policies/no-manual-handoff.md](policies/no-manual-handoff.md) | Never tell the user to do a task manually. |
| `automated-source-access` | [policies/automated-source-access.md](policies/automated-source-access.md) | Automate only by permitted routes; stop at the first refusal; on-site-only items go to the acquisition queue and work continues; FamilySearch use is paced. |
| `new-source-targets` | [policies/new-source-targets.md](policies/new-source-targets.md) | FamilySearch is allowed again, paced; new sites worth a script go to the Script Builder thread and research carries on. |
| `browser-checks` | [policies/browser-checks.md](policies/browser-checks.md) | A browser check goes to the Script Builder thread, which works out an automated step; research carries on. |
| `originals-retention` | [policies/originals-retention.md](policies/originals-retention.md) | Keep whole authored works; for registers keep the page and crop only. Raw family scans stay in `media/originals/` (local, out of git); `manual/` is only an inbox. PDFs stay out of git. |
| `site-image-copies` | [policies/site-image-copies.md](policies/site-image-copies.md) | Shrink family scans as they are copied into `media/docs/`; full size stays in `media/originals/`. |
| `direct-ancestor-focus` | [policies/direct-ancestor-focus.md](policies/direct-ancestor-focus.md) | Research direct ancestors, their timelines and key events; no work on cousins, siblings or other descendants. |
| `agent-threads` | [policies/agent-threads.md](policies/agent-threads.md) | Delegate tasks to Claude Ultra Haiku threads in the Family Tree Workers group; no worktrees; verify child results. |
| `keep-recorded-facts` | [policies/keep-recorded-facts.md](policies/keep-recorded-facts.md) | Never remove or withhold recorded facts on privacy grounds; the user decides. |

Read the matching policy file before applying it. A draft or chat proposal is not policy until it is approved and written to `policies/<slug>.md`.

## Primary workflow (read → write)

The vault is for **judgment and narrative**, not for treating machine extracts as finished work.

1. **Read the evidence** in `sources/corpus/<slug>/`: prefer **`transcription*.md`**, **`translation*.md`**, and **`reference.md`** when present; use **`extracted.pdf.md` / `extracted.web.md`** or the file under **`media/`** when that is what you have.
2. **Integrate** defensible facts and (where rights allow) short quotations into **`people/*.md`**, **`stories/*.md`**, **`topics/*.md`**, or a thin **`sources/*.md`** card—always with **repo-relative links** back to the bundle.
3. **Move the evidence:** **relocate** cited **images, PDFs, and screenshots** into **`media/`** or **`sources/corpus/<slug>/`** and link them there—do **not** delete those source files. Notes cite the moved artifacts.
4. **`research/`** is working space; fold stable conclusions into those canonical files and trim redundant memos.

Scripts (below) handle **sync, ingest, and validation**. They do not replace opening the markdown or PDF and writing what you learned.

## Content types (Markdown)

| Dir | Holds |
|-----|--------|
| `stories/` | Multi-gen or long-form essays rendered as **visual scrollytelling** on the web app. Each story has two files: `<slug>.md` (vault markdown with `# Title` and `## Section` headings) and `<slug>.scrolly.json` (sidecar configuring the visual layout). See **Building a story** below. |
| `topics/` | Places, institutions, themes, and regional family hubs (`topics/index.md` hub). Includes former "line hubs" (Persia, Zara, Lewis/Stump, Evans/Cerpa-Pérez). |
| `sources/*.md` | **Citation cards**: short summary, links to people, pointer into corpus. Optional YAML `corpus:` + `kind: pdf\|web`. |
| `index.md` | Vault map (tables for `media/` layout). |
| `policies/` | Approved policies, one file per slug (`policies/<slug>.md`). Working vault, not reader-facing genealogy. |
| `manual/` | **Gitignored inbox** for rough drops (scans, exports, browser downloads). **Agents:** read what is already there, integrate facts into `people/` / corpus `reference.md`, **relocate** cited binaries to **`media/`** or **`sources/corpus/<slug>/`** (never delete—only move once a canonical path exists). Ingest scripts refresh bundles; the deliverable is vault prose + corpus evidence. `manual/README.md` is a one-line folder label for humans—not agent guidance. |

**Regional hubs (in `topics/`):** `topics/persia.md` (Persia trunk); `topics/zara-italy-dalmatia.md` (Zara); `topics/evans-cerpa-perez-london-chile.md` (London Evans × Chile).

## Sources: corpus bundles

Path: `sources/corpus/<slug>/` — inventory: [sources/corpus/README.md](sources/corpus/README.md). **Held map:** [sources/master-source-list.md](sources/master-source-list.md). **Acquisition map:** [sources/acquisition/index.md](sources/acquisition/index.md) → queue [`queue.yaml`](sources/acquisition/queue.yaml) (hand-maintained; view script `acquisition_queue_report.py`; no completeness checker). **Playbooks:** [sources/wishlist/README.md](sources/wishlist/README.md).

| File | Meaning |
|------|---------|
| `source.yaml` | `remote.primary_pdf_url`, `remote.webpage_url`, `fetches[]` (sha256, etag, last-modified). |
| `files.media_reference` | **Canonical PDF** under repo root (e.g. `media/...`) when the scan lives in `media/` — corpus does **not** duplicate bytes. |
| `original.pdf` | Only for **remote** ingests (`--url`); PDF stored in the bundle. Local ingests omit this. |
| `household.json` (optional) | Puts the record on `/map/london`: address, position, family (`web/london-families.json`), year, source, and `links` keyed `"Name, Relationship"` to person slugs. Names, ages and occupations are read from the table in `transcription.md`; do not repeat them here. |
| `extracted.pdf.md` | Machine extract (pymupdf4llm); frontmatter `source_file` points at `media/...` or `original.pdf`. |
| `mirror.html` | Raw HTML snapshot. |
| `extracted.web.md` | Trafilatura extract from mirror. |
| `transcription*.md`, `translation*.md`, `*.en.md` (optional) | Human cleanup of the same source (e.g. `transcription-translation.en.md` next to `extracted.pdf.md`); register in `source.yaml` `files` when used. |

**Ingest:** `.venv/bin/python scripts/ingest_source.py` subcommands `pdf`, `web`, `status`. Create venv once: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`. **Roadmap for richer PDF→MD:** [corpus/CONVERSION-PLAN.md](sources/corpus/CONVERSION-PLAN.md).

Offline web/PDF captures live in **`sources/corpus/<slug>/`** (`mirror.html`, `original.pdf`, extracts) — not a separate mirrors tree.

## Binaries & legacy

| Dir | Holds |
|-----|--------|
| `media/` | Evidence: albums, collections, docs inbox, publications, charts, military PDFs, loose images. See `index.md` **Media layout**. |
| `archive/` | Gramps/RM exports, sun charts, legacy GEDCOM (no longer used by sync), personal files. **Not** canonical tree. Catalog: `archive/index.md`. |
| `sources/legacy-index.md` | Catalog of pre-reorg paths if still referenced. |

Do **not** commit or edit `.venv/`, `__pycache__/`, `.mypy_cache/`.

## Scripts (hygiene & ingest)

Optional tooling—not a substitute for reading corpus files and editing prose.

**New sites:** when research starts using a site through the browser, write a `scripts/<site>.py` for the requests it makes (search, record, download), with the site's pacing and stop-on-refusal, and list it below.

**Vault prose and markdown:** do not add unmaintained repo-wide “rewrite” scripts over `people/`, `topics/`, `stories/`, or `sources/corpus/` (regex sweeps, batch find-replace tools, etc.). Prefer deliberate, reviewable edits—e.g. focused chat sessions or small hand-edited diffs—so tone, links, and evidence stay accurate.

- `validate_family_tree_json.py` — validate `family-tree.json` (schema 1 or 2).
- `validate_vault_identity.py` — fail on slug `treeId`s, YAML/JSON parent or vital disagreement, tracker drift, or coverage-list drift.
- `sync_family_tree_json.py` — fill empty JSON vitals from `people/*.md` (`treeId`); JSON wins when a field is already set. Does not move topology or overwrite display names. Vault-only (no GEDCOM). `merge_gedcom_vitals_into_family_tree.py` is a backward-compatible wrapper.
- `shrink_site_copies.py` — shrink `media/docs/` scans whose full-size original is in `media/originals/` (`--check` lists them; skips committed images). Run on each batch copied to the site.
- `geocode_places.py` — add OpenStreetMap coordinates and country to `web/place-geo.json` for direct-ancestor places and all birthplaces that are missing (the country colours the charts); `--check` lists them. Run after adding places. Do not type coordinates by hand when the lookup can find them.
- `generate_ancestor_tracker.py` — rebuild ancestor slot tables in `ancestor-tracker.md` from the JSON walk; preserve dead-end commentary.
- `ingest_source.py` — corpus PDF/web ingest + provenance (`--no-page-markers` to skip `<!-- page N -->` breaks). **Web:** optional `--public-url` when `--url` is a fetch-only endpoint (e.g. MediaWiki REST HTML); **403** from Wikimedia falls back to **curl** for the same URL.
- `batch_pdf_extract.py` — run `ingest_source.py pdf` for each row in `sources/corpus/pdf-ingest-manifest.yaml` (use `.venv/bin/python scripts/batch_pdf_extract.py`).
- `ingest_all_media_pdfs.py` — ingest `media/**/*.pdf` not yet in corpus; **default easy tier** skips charts, NYPL scan folders `…/1/`–`9/`, and PDFs **>12 MiB**; `--all` for full sweep (`--dry-run`, `--limit N`).
- `source_coverage_report.py` — corpus bundles vs `sources/**/*.md` link coverage (excludes `sources/wishlist/`).
- `acquisition_queue_report.py` — print `sources/acquisition/queue.yaml` views (counts, P1, `access.repository`). Does not verify corpus.
- `generate_corpus_bibliography.py` — regenerate `sources/corpus-bibliography.md` (one inbound link per `corpus/<slug>/`).
- `corpus_extract_health.py` — optional inventory of thin machine extracts (still **read** `transcription*` / `translation*` / `reference.md` / PDFs in the bundle).
- `marker_reextract.py` — re-extract broken `extracted.pdf.md` files using **marker-pdf** (Surya OCR). Handles image-only scans, RTL scripts (Farsi/Arabic), multi-column layouts, and Google Books doubled-text artifacts that `pymupdf4llm` cannot. Single: `--slug <slug>`; batch: `--manifest sources/corpus/reextract-manifest.yaml`. Use `--force-ocr` for image-only PDFs, `--backup` to keep old `.bak`. Manifest (`reextract-manifest.yaml`) lists all broken files with strategy/priority.
- `generate_ancestor_coverage_list.py` — rebuild `people/ancestor-coverage-list.md` from the JSON ancestor walk rooted at Archer `I7` and Sloan `I6`.
- `bl_search.py` — British Library catalogue (Primo `primaws`); `make bl-check` or `eval "$(scripts/bl_session_env.sh)"`. Shelf/site: `search "…" --local-first --skip-delivery N` — [policies/bl-catalogue-session-harvest.md](policies/bl-catalogue-session-harvest.md).
- `irdc_search.py` — Iran Press Archive (`archive.irdc.ir`); `make irdc-check` or `scripts/irdc_search.py login --check`. Credentials: `.env` `IRDC_USERNAME` / `IRDC_PASSWORD`. Policy: [irdc-session-harvest.md](policies/irdc-session-harvest.md). Playbook: [`projects/irdc_harvest/`](projects/irdc_harvest/AGENTS.md).
- `davel.py` — Archives cantonales vaudoises (`davel-vd.ch`): Vaud parish and civil registers. `harvest` the browser-check cookie, then `search`, `volume`, `download` (into `~/.cache/family_tree/davel/`), `pages` (thumbnail sheets or full pages, run with `.venv/bin/python`) and `get URL -o FILE`. Aubonne is `eb-8-*`. Limits: [automated-source-access.md](policies/automated-source-access.md).
- `noorlib.py` — save named page images from a Noor Digital Library book (`pages BOOK_ID N… -o DIR`) through browser-fleet, 10 s apart. Limits: [automated-source-access.md](policies/automated-source-access.md).
- `bmdregisters_search.py` — free name index of TNA non-parochial registers (RG 4–8, including Quakers) at bmdregisters.co.uk; no login; one page per run, 10 s apart. Never requests paid details or images. Searching a parent's name lists children as `[Father: …]`.
- `gda_bayern.py` — Bavarian State Archives finding aids (`gda.bayern.de`): `search "Knecht Wasserlos" … [--archive StAWü]` through browser-fleet profile `gda-bayern`, 10 s apart; no login.
- `freereg_search.py` — FreeREG UK parish register index (`freereg.org.uk`): `search` with `--last-name`, optional `--first-name`, years, `-c` county codes, `--inclusive` / `--fuzzy`; `record URL` opens one result; profile `freereg`, 10 s apart. Finding aid only ([automated-source-access.md](policies/automated-source-access.md)).
- `freecen_search.py` — FreeCEN UK census index (`freecen.org.uk`): `search` (optional `--census-year`, `--county` code list, `--place` with `--nearby`, `--sex`, `--age` or `--birth-from`/`--birth-to`, `--birth-county` with `OVF` for overseas, `--occupation`) and `record` on `/search_records/…`; profile `freecen`, 10 s apart. Finding aid only.
- `bna_search.py` — British Newspaper Archive (`britishnewspaperarchive.com`): `check`, `search` (`--page`, `--newspaper` / `--place` via filter drawer `#publication-title`), `viewer`; profile `bna`, 10 s apart ([automated-source-access.md](policies/automated-source-access.md)).
- `fmg_search.py` — FMG Medieval Lands (`fmg.ac/Projects/MedLands/`): `check`, `contents`, `chapter`, `find`; profile `fmg`, 10 s apart (curl often 406).
- `medievalgenealogy_search.py` — medievalgenealogy.org.uk: `check`, `search`, `page`; profile `medievalgenealogy`, 10 s apart (FreeFind via browser).
- `gro_search.py` — GRO online index: `check` (login gate); `search` explains no automation (account + terms).
- `deceasedonline_search.py` — Deceased Online UK burials: `check`, `search`; profile `deceasedonline`, optional `.env` login, 10 s apart.
- `findagrave_search.py` — Find a Grave memorial search; profile `findagrave`, 10 s apart.
- `billiongraves_search.py` — BillionGraves person search; profile `billiongraves`, 10 s apart.
- `arar_search.py` — Pan-Armenian Digital Library / dLibra (`arar.sci.am`): `check`, `search`, `record`, `pdf`; profile `arar`, 10 s apart; browser-check retry via `fleet_challenges.settle_page` ([browser-checks.md](policies/browser-checks.md)).
- `nla_haygirk.py` — NLA Armenian Book Koha (`haygirk.nla.am`): `check`, `search`, `record`, `pdf`; profile `nla-haygirk`, Cloudflare settle, 10 s apart; `fleet_browser_retry` (fresh tab after failed settle).
- `nla_tert.py` — NLA Armenian periodicals Koha (`tert.nla.am`): `check`, `search`, `record`, `archive`, `pdf`; same profile **`nla-haygirk`**; `/archive/…` scan folders; 10 s apart.
- `nla_search.py` — National Library of Armenia full-text search (`search.nla.am`) of about 800,000 scanned periodical issues: `search` (several queries a run, `--from`/`--to` years, `--save`), `page DOC_ID N…` (machine text), `pdf DOC_ID -o FILE` (often HTTP 503; stop at the first). Profile **`nla-haygirk`**, 10 s apart. Try classical and reformed spellings, and both Սողոմոն and Սոլոմոն; check numbers on the image.
- `nplg_search.py` — NPLG Iverieli DSpace (`dspace.nplg.gov.ge`): `check`, `search`, `item`, `download`; `envfv` from homepage `sourcefv` (user-approved 31 Dec 2026), 10 s apart.
- `irandoc_search.py` — IranDoc Ganj theses (`ganj.irandoc.ac.ir`): `check`, `search`, `record`; profile `irandoc` when reachable; 10 s apart.
- `hungaricana_search.py` — Hungaricana (`library.hungaricana.hu`): `check`, `search`, `view`; profile `hungaricana`, 10 s apart (curl often 403).
- `bodiam_mill.py` — Bodiam Mill local history (`www.bodiam-mill.net`): `check`, `page`, `batch`; profile `bodiam-mill`, aMember verify + CDP `outerWidth` init shim, **10 s** apart ([browser-checks.md](policies/browser-checks.md)).
- `dalmaziaeu_search.py` — Fondazione Rustia Traine (`dalmaziaeu.it`): `check`, `page`; profile `dalmaziaeu`, 10 s apart (Cloudflare; run `check` first).
- `matricula.py` — Matricula parish registers (`data.matricula-online.eu`): `pages wuerzburg/alzenau/00110 178 … -o DIR` saves named viewer pages through browser-fleet profile `matricula`, 10 s apart. Only volumes the user has approved: [automated-source-access.md](policies/automated-source-access.md).
- `rgia_search.py` — Russian State Historical Archive catalogue (`fgurgia.ru`): `search "Сагинов" … [--max N]` lists file titles and person cards (first page, 20 files), `page URL` opens one; profile `rgia`, 10 s apart; no login. Word endings matter: try several cases.
- `thurgau.py` — Thurgau archive portal (`archivportal.tg.ch`, which replaced `query-staatsarchiv.tg.ch`): `search` the catalogue and read a `record` through browser-fleet (`fleet_browser.py`).
- `scriptorium_search.py` — BCU Lausanne Scriptorium (`scriptorium.ch`) full-text search, highlight crops, and page stitch. No login. Playbook: [`projects/scriptorium/`](projects/scriptorium/AGENTS.md).
- `irish_genealogy.py` — [IrishGenealogy.ie](https://www.irishgenealogy.ie) civil/church index search (`search`), record `view`, civil register `pdf` download; paced GET. Church index gaps vary by parish.
- `nai_census.py` — National Archives of Ireland 1901/1911 census (`nationalarchives.ie`): `check`, `search`, `record`, `image`; profile `nai-census`, hash SPA + curl PDFs, 10 s apart.
- `nli_registers.py` — NLI Catholic parish registers (`registers.nli.ie`): `parishes`, `parish`, `pages`, `capture`, `scan` via browser-fleet profile `family-tree` (not curl; plain HTTP user agents blocked). **10 s** between pages across runs; block/CAPTCHA handling per [automated-source-access.md](policies/automated-source-access.md). `capture ID --page N… -o "p{page}.jpg"` saves each whole page at full zoom (about 4,000 px) and refuses if anything is missing. Direct-ancestor folios only.
- `dodis_search.py` — Dodis (`dodis.ch`): `search`, `doc` via browser-fleet.
- `digar_search.py` / `enewspaper_search.py` — Veridian newspapers (`dea.digar.ee`, `e-newspaperarchives.ch`): `search`, `pdf`; shared `_veridian.py`. **e-newspaper often blocked** (no `cf_clearance`) — optional; use Le Temps / Scriptorium instead ([research/e-newspaper-cloudflare.md](research/e-newspaper-cloudflare.md)).
- `hathitrust_search.py` — HathiTrust (`catalog.hathitrust.org`): `check`, `search` (profile `hathitrust`, Firebird SPA), `volumes` (Bibliographic API by ISBN/LCCN/OCLC/record number — plain HTTP, not keyword search); **10 s** apart. Catalog UI is Cloudflare **managed** on curl; OAI at `oai.hathitrust.org` is open.
- `worldcat_search.py` — WorldCat (`search.worldcat.org`): `check`, `search`, `title` (profile `worldcat`; accept Terms modal; SSR shell on curl); **10 s** apart.
- `glac_search.py` — Glendale Library BiblioCommons (`glac.bibliocommons.com`): `check`, `search` (profile `glac`; curl often **202**); **10 s** apart.
- `umich_search.py` — U-M library catalog (`search.lib.umich.edu`): `check`, `search`; profile **`umich`**; curl **403** (Cloudflare); 10 s apart.
- `qdl_search.py` — Qatar Digital Library (`qdl.qa`): `check`, `search`, `archive`, `pages`, `pdf`; profile `qdl`, Cloudflare retry + IIIF manifests, 10 s apart.
- `gallica_search.py` — Gallica (BnF): `search`, `ark` via browser-fleet.
- `bsb_search.py` — Munich Digital Collections (`digitale-sammlungen.de`): `search` titles and full texts via browser-fleet, 10 s apart; `inside` one volume and `page` images through the public IIIF API, 5 s apart.
- `dikaz.py` — Research Library of Zadar (`dikaz.zkzd.hr`), Zara almanacs and newspapers: `info`, `page` by item number, plain HTTP, 10 s apart. Only items the user has approved: [automated-source-access.md](policies/automated-source-access.md).
- `bonn_ulb.py` — ULB Bonn: `search` (`/search/quick`), `periodicals` (topic 3080607); profile `bonn-ulb`.
- `bar_search.py` — Swiss Federal Archives (`www.recherche.bar.admin.ch/recherche/`): `search`, `unit`; profile `bar`.
- `ais_ra_search.py` — Estonian AIS (`ais.ra.ee`): `units`, `view`, `family` via paced GET.
- `tna_search.py` — National Archives Discovery API: `search`, `detail`, `children`, `download`. Discovery also lists older snapshots of county archives (e.g. Kendal Quaker `WDFCF` on TNA). Its Chancery entries name parties and places.
- `cascat.py` — Cumbria Archives CASCAT (`archiveweb.cumbria.gov.uk/CalmView`): `search`, `record` via browser-fleet profile `cascat`; 10 s apart. Fuller or newer catalogue text than TNA; see [automated-source-access.md](policies/automated-source-access.md).
- `lancat.py` — Lancashire Archives catalogue (`archivecat.lancashire.gov.uk`): `search`, `record` via browser-fleet; 5 s apart. Old spellings matter: try several.
- `letemps_search.py` — *Le Temps* archives: `search`, `harvest` (IIIF page); profile `letemps`.
- `dazd_search.py` — DAZD Zadar (`dazd.hr`, `vodic.dazd.hr`): `registers`, `fond`, `pregled`, `page` (saves one register page: `page <viewer URL> <n> -o out.jpg`).
- `sjas_search.py` — Archives of Slovenia catalogue (`vac.sjas.gov.si`): `search`, `page` via browser-fleet, 10 s apart; no login. Use Slovenian titles.
- `arhinet_search.py` — ARHiNET / HAIS (`arhinet.arhiv.hr`): `search`, `record`, `hais` via browser-fleet.
- `zurich_archives.py` — Zürich State Archives search: `search`, `detail` via browser-fleet.
- `bbld_search.py` — BBLD Baltic biographies (`bbld.de`): `gnd` via browser-fleet.
- `fleet_challenges.py` — Cloudflare settle + CapSolver Turnstile/reCAPTCHA; used by `fleet_browser.Browser.navigate()` / `read(settle=True)`.
- `fleet_browser.py` — paced `Browser` context manager; exclusive **per-profile** `flock` under `~/.cache/family_tree/fleet_locks/` so concurrent scripts queue instead of invalidating leases; helpers `snapshot`, `click_dom`, `type_ref`, `press_key`.

**Web prebuild (Vercel):** `web/scripts/check-markdown-links.mjs` (links in all hand-written pages), `web/scripts/copy-static-files.mjs` (static mirror). Invoked via `make preflight` / `make build` at repo root — see **Pre-deploy preflight** under Deployment.

## Deployment (Vercel)

**Live site:** <https://family-tree-lewis.vercel.app/>

**GitHub repo:** `TonyLLondon/family_tree` (private). Vercel auto-deploys on every push to `main`.

### Pre-deploy preflight (`Makefile`)

Vercel runs `web/package.json` **`build`** in order:

1. `web/scripts/check-markdown-links.mjs` — every internal link in `people/`, `stories/`, `topics/`, `sources/` and `research/` markdown (machine extracts excepted) must resolve (same rules as the site: `web/lib/vaultHref.mjs`, `web/lib/siteTargets.mjs`). A link to a folder opens its `/folder/…` picture page, so give it a name as link text; a folder of PDFs only fails. Links to unpublished files show as plain text; path-like link text ending in `.md` fails the build. It also fails when a `people/`, `topics/` or `stories/` page shows a code to readers: a tree number (`I101`, `F50`), a Findmypast reference, a repo path or a script name (`codeInProse` in `web/lib/fileCaption.mjs`), or when a file in a linked picture folder would be captioned with its scan code (add a caption to `READ` in the same file). Exact copies of a file in one folder show once. Tree numbers belong in `treeId` front matter; record references belong in the corpus `reference.md` or `sources/findmypast-record-references.md`.
2. `web/scripts/copy-static-files.mjs` — copies `media/`, `sources/corpus/`, and repo-root `family-tree.json` into `web/public/files/`.
3. `next build`

If step 1 fails, the deployment never updates production (no new static copy, no SSG). **Run preflight before pushing large vault or corpus changes to `main`.**

From the **repository root** (not `web/`):

| Target | What it runs |
|--------|----------------|
| `make preflight` | Steps **1–2** only — Vercel-aligned, usually tens of seconds |
| `make preflight-full` | `preflight` + `scripts/validate_family_tree_json.py` (needs `.venv`) |
| `make build` | Full steps **1–3** — local production build (`cd web && npm run build`) |
| `make check-links` | Link check only |
| `make check-copy` | Static file mirror only |
| `make help` | Lists targets |

**Vercel project settings:**

| Setting | Value |
|---------|-------|
| Root Directory | `web` |
| Framework | Next.js (auto-detected) |
| Build command | `npm run build` (runs prebuild copy script first) |
| Plan | Hobby (free) |

**How static files are served on Vercel:**

The `/files/[...path]` API route uses `fs.readFileSync` at runtime, which works for local dev but not on Vercel's serverless functions (files aren't on the function's filesystem). Instead:

1. `web/scripts/copy-static-files.mjs` runs before `next build` (via the `build` script in `package.json`).
2. It copies `../media/`, `../sources/corpus/`, and repo-root `family-tree.json` into `web/public/files/` (same paths as `/files/…` on the site). On macOS it clones the files, so a local build takes no extra disk space for them.
3. Next.js serves `public/files/` as static CDN assets — requests to `/files/media/…`, `/files/sources/corpus/…`, and `/files/family-tree.json` are served from the edge without invoking a serverless function.
4. Edge `web/proxy.ts`: `.md`/`.yaml` under `/files/` rewrite to `/view/…` (unless `?raw`). `/view/` pages are **pre-rendered at build time** via `generateStaticParams` (SSG) — the build reads from the full repo, so local dev and production serve identical rendered HTML with no serverless function.
5. `web/public/files/` is gitignored (build artifact, regenerated each deploy).
6. `next.config.ts` has `outputFileTracingExcludes` to prevent the ~1 GB of static files from being bundled into serverless functions (Vercel's 300 MB function limit).

**What's gitignored (not deployed):**

| Dir | Why |
|-----|-----|
| `archive/` | PPTX sun charts, Gramps exports, legacy GEDCOM, personal files — not needed by the web app |
| `manual/` | Unprocessed inbox scans — file into `media/` or `sources/corpus/` before they appear on the site |
| `web/node_modules/`, `web/.next/` | Build artifacts |
| `web/public/files/` | Generated at build time by the prebuild copy script |

**Portrait images:** Extracted JPGs from the sun-chart PPTX live in `media/images/portraits/`. Previously in `archive/sun-charts/…` (gitignored). Referenced by `portrait:` on person pages and by `stories/*.scrolly.json`.

## Building a story

Stories are **side-by-side image + text pages** on the web app — each section gets a full-viewport layout with the image on the left (55%) and text on the right (45%), navigated by arrow keys, trackpad swipe, touch swipe, or click. Every story needs **two files** in `stories/`:

| File | Purpose |
|------|---------|
| `<slug>.md` | Vault markdown. Structured as `# Title` then `## Section` headings. Each `##` section becomes one page (side-by-side image + text). Sections after `scrollyStepCount` render as a scrollable appendix. `###` subsections within a `##` render inside the same text panel. |
| `<slug>.scrolly.json` | Sidecar controlling the visual layout: `hero` (title, subtitle, era, optional `image` + `focal` for the card and cover when the first step's picture is not the right one), `scrollyStepCount` (how many `##` sections are paged vs appendix), and `steps[]` (one per paged section, each with `era` string and `media: { src, alt, caption? }`). |

**Sidecar shape (standard story):**

```json
{
  "hero": { "title": "…", "subtitle": "…", "era": "1860 – 1940" },
  "scrollyStepCount": 7,
  "steps": [
    {
      "era": "1860 – 1880",
      "media": {
        "src": "media/context/london-clerkenwell/some-image.jpg",
        "alt": "Description for accessibility",
        "caption": "Caption shown bottom-right over the image"
      }
    }
  ]
}
```

**Sidecar shape (scrapbook — used by certi-ricordi):**

```json
{
  "hero": { "title": "…", "subtitle": "…", "era": "…" },
  "layout": "scrapbook",
  "scrollyStepCount": 0,
  "steps": [],
  "pages": [
    { "image": "media/docs/certi-ricordi/Nonna000.jpg", "alt": "Page description" }
  ]
}
```

**Image paths** in `steps[].media.src` or `pages[].image` are **repo-relative** (e.g. `media/docs/alfred-evans-baptism-holy-redeemer-clerkenwell-1893.jpg`). The web app resolves them to `/files/…` URLs via `photoPublicPath`. Use family photos from `media/docs/` or `media/images/portraits/` where available; use context images from `media/context/<topic>/` for scenes, maps, and landmarks. Each `media/context/<topic>/` directory must include a `CREDITS.md` listing source and licence for every image.

**How it renders:** `web/components/StoryNarrative.tsx` renders all stories with side-by-side image + text layout. Navigation: keyboard arrows, trackpad horizontal swipe, touch swipe, and click arrows. Features: cover page (hero with blurred first-image preview), per-page era ribbon and image caption, lightbox zoom, URL hash deep-linking, progress bar, and appendix view for sections beyond `scrollyStepCount`. Both standard (`steps[]`) and scrapbook (`pages[]`) sidecars are normalised to the same page model by the route. If no `.scrolly.json` sidecar exists, the story falls back to a plain `PageShell` + `MarkdownContent` article layout.

**Checklist for a new story:**

1. Write `stories/<slug>.md` with `# Title`, then `## Section` per visual beat, then `## Evidence` / `## Related` as appendix.
2. Gather images: family photos in `media/docs/`; download CC/public-domain context images to `media/context/<topic>/` with a `CREDITS.md`.
3. Create `stories/<slug>.scrolly.json` matching the number of `##` sections to `scrollyStepCount` and `steps[]`.
4. Link the story from the relevant `topics/*.md` hub (not from unrelated hubs — Evans stories link from `evans-cerpa-perez-london-chile.md`, not from `persia.md`).
5. Test locally: `scripts/web_dev.sh start` → visit `/stories/<slug>`.

## Research approach

The project works **generation by generation, parent by parent**, pushing each direct line back as far as records allow. The [ancestor-tracker.md](ancestor-tracker.md) is the dashboard for this effort.

**Method:** For each person on the frontier (the deepest known ancestor in a line), search for their baptism/birth record — which names their parents — then catalog the record in `sources/corpus/`, add the parents to `family-tree.json`, create `people/*.md` pages, and update the tracker. Repeat.

**Evidence standards:** Every parent-child link should be supported by at least one primary record (baptism, burial, marriage, or family register) or a printed family history such as Burke or Cokayne ([published-confidence](policies/published-confidence.md)). Where the link rests on circumstantial evidence only (e.g. sole bearer of a surname in a parish, consistent birth spacing, naming patterns), it is marked 🔗⚠ in the tracker and flagged as "unconfirmed" in the person page. The [sources/wishlist/](sources/wishlist/) captures what would be needed to resolve each gap.

**Scope:** direct ancestors only, with their timelines and key events ([direct-ancestor-focus](policies/direct-ancestor-focus.md)).

**Priorities:** Shallow dead ends first — lines that stop earliest offer the most generational gain per research effort. The tracker's "Dead ends" section ranks these. Currently the shallowest lines are the Chilean (Cerpa/Pérez/González/Escobar, Gen 4–5) and French (Bottin/Baudouin, Gen 6).

**FamilySearch** is in use again from 31 December 2026, within the [paced limits](policies/automated-source-access.md#familysearch).

**Tools:** `scripts/fs_search.py` for catalog, `films`, `fetch`, `browse`, `detail`, `image`, and **`records`** (try CLI first). **When `records` personas API stalls (WAF):** **browser-fleet** profile **`familysearch`** — policy [§ Indexed record search (browser)](policies/familysearch-session-harvest.md#indexed-record-search-browser) — same query params for any event type; use UI **`f.recordType`** to disambiguate vitals (separate from WAF). Session: [policies/familysearch-session-harvest.md](policies/familysearch-session-harvest.md) — `make fs-check` or `eval "$(scripts/fs_session_env.sh)"`; re-login on the **active fleet lease** via `.env` when the tab is logged out. Do not commit live tokens. See **FS blocking matrix** before bulk `fetch`. Center-only films need a browser relay; evidence lands in `sources/corpus/<slug>/reference.md`.

## Editorial voice

Treat **reader-facing genealogy** as distinct from **working vault** material.

| Audience / role | Paths | Voice |
|-----------------|-------|--------|
| **Prose & engagement** | `people/*.md`, `topics/*.md`, `stories/*.md` | Continuous prose: clear biographical or topical writing that a non-genealogist can read. Lead with people, places, and story; explain context in plain language. |
| **Working vault** | `research/`, `manual/`, `index.md`, `policies/`, `sources/*.md` cards, `sources/corpus/*` extracts | Operational detail is fine: tables, filing codes, wishlists, GEDCOM/file-level provenance, sync notes. Section headings **`research/`** and corpus **`reference.md`**: use **Open gaps**, **Search backlog**, **Acquisition paths**, or **Follow-on searches** — not **Recommended next steps** (reserved for chat closings; [agent-next-steps](policies/agent-next-steps.md)). |

**Banned in reader-facing prose (`people/`, `topics/`, `stories/`):** corrective “It is **X**, not **Y**” / “This is **A**, not **B**” sentences (and close variants). State what the evidence shows; avoid preachy negation and AI-style contrast framing.

Machine and export identifiers do not appear on **people/topics/stories** pages. Tree numbers stay in YAML frontmatter (`treeId`); record references go in the corpus `reference.md`, or in `sources/findmypast-record-references.md` when the record has no corpus folder. A FamilySearch shared-tree person number may stand in **Evidence** as a citation. The link check fails the build on the rest.

**No direct FamilySearch or other platform links in people/topics/stories pages.** All FamilySearch record data must first be transcribed into `sources/corpus/<slug>/reference.md` (with record IDs, dates, names, image ARKs). People pages then cite the **corpus reference** or **source card** — never a raw `familysearch.org` URL. This keeps the vault self-contained: if FamilySearch changes URLs or access, the evidence is already captured locally.

**Collaborative tree references (FamilySearch Tree, Geni, Geneanet, Ancestry).** These are *secondary sources* — records of another researcher's work, not primary evidence. They are valuable as reference points, attribution, and aggregated citations. Handle them as follows:

| Source type | Corpus treatment |
|-------------|------------------|
| **Primary record** (baptism, census, civil register, etc.) | Must be transcribed into `sources/corpus/<slug>/reference.md` |
| **Collaborative tree** (FS Tree person, Geni profile, Geneanet tree, Ancestry tree) | Create a corpus entry per researcher/tree covering the family cluster (e.g. `geneanet-meazza-addobbati/`). List the person IDs, contributing researcher, platform, and what data the tree provides. People pages cite this corpus entry. |

Tree person IDs (e.g. `GW1S-CGK`, Geni numeric IDs) are kept in the corpus `reference.md` as identifiers — they are breadcrumbs for future researchers, not evidence of anything. The people page Evidence section cites the **corpus entry** (e.g. "Meazza Geneanet tree") and names the contributing researcher where known.

## Browser (when curl / IA metadata is not enough)

**browser-fleet (default for this vault):** [research/browser-fleet.md](research/browser-fleet.md) — `mcpbundles local call browser-fleet fleet_doctor` then `fleet_acquire` / `fleet_navigate` / `fleet_snapshot`. Policy: [policies/browser-fleet-vault.md](policies/browser-fleet-vault.md). **Do not use T3/Cursor `preview_*` tools** for family_tree browser work. FamilySearch token: [policies/familysearch-session-harvest.md](policies/familysearch-session-harvest.md). Wayback / IA books: MCPBundles **`internet-archive`** server (not fleet).

**MCPBundles Hub browser** (Picofile, some shop pages): table below. Do not use Playwright headless or macOS `open` for vault browser work.

| Rule | Detail |
|------|--------|
| **CLI** | `mcpbundles call <tool> --as mcpbundles_prod --server browser` |
| **Session** | One browser MCP call per shell command (no `&&` chains). |
| **Open a page** | `browser-resize-d4c` → `browser-navigate-d4c` → `browser-snapshot-d4c` before click/type. |
| **Click / type** | Use `ref` + `element` from the latest snapshot (`browser-click-d4c`, `browser-type-d4c`). |
| **Gated hosts (Picofile)** | Snapshot may omit the link; `browser-evaluate-d4c` for `document.querySelectorAll('a')` or click **دریافت لینک دانلود**, then read `#downloadLinkInput` — curl the direct URL into `manual/`. |
| **After download** | Relocate binaries from Chrome Downloads via `manual/` into `media/` or `sources/corpus/` (read, cite, integrate—same as **Content types → `manual/`** above). |
| **Discover tools** | `mcpbundles tools --as mcpbundles_prod --server browser` (slugs include hash suffix, e.g. `-d4c`). |

Typical resize + navigate:

```bash
mcpbundles call browser-resize-d4c --as mcpbundles_prod --server browser -- width:=1440 height:=900
mcpbundles call browser-navigate-d4c --as mcpbundles_prod --server browser -- url=https://example.com/
```

**Tehran Gazette / NLIR 1373:** IA often lacks our PDF filenames — see [research/tehran-gazette-ia-acquisition.md](research/tehran-gazette-ia-acquisition.md) and [sources/wishlist/tehran-gazette-nlir1373.md](sources/wishlist/tehran-gazette-nlir1373.md). Browser target: [Asmane Ketab 4-vol listing](https://asmaneketab.ir/product/%d8%b1%d9%88%d8%b2%d9%86%d8%a7%d9%85%d9%87-%d9%88%d9%82%d8%a7%db%8c%d8%b9-%d8%a7%d8%aa%d9%81%d8%a7%d9%82%db%8c%d9%87/) → Picofile `vaqetefie.rar`.

## Closing messages

This is core agent guidance in `AGENTS.md`, not a policy file.

Every AI reply in this repository ends with **Proposed next steps**: a short list of **agent** follow-on tasks the user can approve, skip, or redirect. Steps must be work the agent can do in-repo or via vault tooling—not user errands (physical visits, purchases, file drops to **`manual/`** or **`media/`**, contacting third parties, or **delegated lookups**). Agents run catalog and web searches themselves and record outcomes in the vault; see [policies/agent-next-steps.md](policies/agent-next-steps.md). Human-only paths stay in wishlist playbooks and queue notes. If the current task is finished, say so and still name agent follow-ons. Do not use proposed next steps (or sign-offs) to ask to **push** or **deploy** unless the user brought up shipping; see [policies/incremental-local-commits.md](policies/incremental-local-commits.md).

## Conventions

- **Links:** repo-relative from the file you edit (e.g. from `people/x.md` use `../sources/...`, `../topics/...`).
- **New remote source:** add `sources/corpus/<slug>/` via ingest; thin card in `sources/<name>.md` pointing at `corpus/<slug>/`.
- **Large PDFs:** Keep canonical scans under `media/`; corpus holds `extracted.pdf.md` + `source.yaml` (+ `original.pdf` only for remote fetches). Consider Git LFS if repo size hurts.
- **Scope:** Only change files needed for the task; match existing frontmatter/link style.

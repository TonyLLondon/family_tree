# Pre-push / pre-deploy checks aligned with Vercel (`web` Root Directory).
# Vercel `npm run build` = check-links → copy-static-files → next build
# From repo root: `make preflight` (fast) or `make build` (full local deploy).

WEB := web
REPO := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
PYTHON := $(REPO).venv/bin/python

.PHONY: help preflight preflight-full check-links check-copy check-tree build lint fs-check bl-check irdc-check

help:
	@echo "Vercel build order (web/package.json):"
	@echo "  1. check-markdown-links.mjs"
	@echo "  2. copy-static-files.mjs"
	@echo "  3. next build"
	@echo ""
	@echo "  make preflight       — steps 1–2 (same fast gates Vercel hits first)"
	@echo "  make preflight-full  — preflight + family-tree.json and vault identity validate"
	@echo "  make build           — full step 1–3 (local production build)"
	@echo "  make check-links     — corpus reference.md links only"
	@echo "  make check-copy      — mirror media/corpus into web/public/files"
	@echo "  make check-tree      — validate_family_tree_json.py + validate_vault_identity.py"
	@echo "  make lint            — eslint (web/)"
	@echo "  make fs-check        — FamilySearch CLI session (fs_session_env.sh --check)"
	@echo "  make bl-check        — BL catalogue CLI session (bl_session_env.sh --check)"
	@echo "  make irdc-check      — IRDC login from .env + session check"

# Matches Vercel through static copy; catches link + missing copy-source failures before push.
preflight: check-links check-copy
	@echo "preflight: OK (Vercel steps 1–2)"

preflight-full: preflight check-tree
	@echo "preflight-full: OK"

check-links:
	node $(WEB)/scripts/check-markdown-links.mjs

check-copy:
	node $(WEB)/scripts/copy-static-files.mjs

check-tree:
	@test -x $(PYTHON) || { \
		echo "check-tree: need $(PYTHON)"; \
		echo "  python3 -m venv .venv && .venv/bin/pip install -r requirements.txt"; \
		exit 1; \
	}
	$(PYTHON) scripts/validate_family_tree_json.py
	$(PYTHON) scripts/validate_vault_identity.py

build:
	cd $(WEB) && npm run build

lint:
	cd $(WEB) && npm run lint

# Requires browser-fleet MCP + signed-in profile `familysearch` (see policies/familysearch-session-harvest.md).
fs-check:
	@test -x $(PYTHON) || { echo "fs-check: need $(PYTHON)"; exit 1; }
	@eval "$$($(PYTHON) scripts/fs_session_env.py --quiet)" && $(PYTHON) scripts/fs_search.py check

# Requires browser-fleet + profile `bl-catalogue` (policies/bl-catalogue-session-harvest.md).
bl-check:
	@test -x $(PYTHON) || { echo "bl-check: need $(PYTHON)"; exit 1; }
	@eval "$$($(PYTHON) scripts/bl_session_env.py --quiet)" && $(PYTHON) scripts/bl_search.py check

# Requires browser-fleet profile `family-tree` and IRDC_* in `.env`.
irdc-check:
	@test -x $(PYTHON) || { echo "irdc-check: need $(PYTHON)"; exit 1; }
	$(PYTHON) scripts/irdc_search.py login --check
# Report gaps and errors across tree, people pages, corpus and source cards.
check-vault:
	.venv/bin/python -m unittest scripts/test_check_vault.py
	.venv/bin/python scripts/check_vault.py

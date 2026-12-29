#!/usr/bin/env python3
"""BL catalogue session harvest — projects/platform_sessions/british_library/AGENTS.md"""
from __future__ import annotations

import argparse
import os
import re
import sys

import _bootstrap  # noqa: F401
from _bootstrap import REPO_ROOT
from british_library_session_fleet import (  # noqa: E402
    BL_PROFILE,
    LEASE_FILE,
    fleet_acquire,
    fleet_doctor_ok,
    fleet_release,
    _catalogue_ui_logged_in,
    ensure_reader_session,
    harvest_bl_token,
    jwt_is_reader,
    load_dotenv,
    login_via_fleet,
    verify_bl_token_http,
)

BL_SEARCH = REPO_ROOT / "scripts" / "bl_search.py"


def _write_bearer(token: str) -> None:
    text = BL_SEARCH.read_text(encoding="utf-8")
    if "BL_BEARER_TOKEN = (" in text:
        new_text, n = re.subn(
            r'BL_BEARER_TOKEN = \(\s*"[^"]*"(?:\s*\n\s*"[^"]*")*\s*\)',
            f'BL_BEARER_TOKEN = "{token}"',
            text,
            count=1,
        )
    else:
        new_text, n = re.subn(
            r'BL_BEARER_TOKEN = "[^"]*"',
            f'BL_BEARER_TOKEN = "{token}"',
            text,
            count=1,
        )
    if n != 1:
        print("ERROR: could not patch BL_BEARER_TOKEN in bl_search.py", file=sys.stderr)
        sys.exit(1)
    BL_SEARCH.write_text(new_text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Harvest BL Primo JWT via browser-fleet")
    parser.add_argument("--login", action="store_true")
    parser.add_argument("--no-write", action="store_true")
    parser.add_argument("--keep-lease", action="store_true")
    parser.add_argument("--owner", default="family-tree-bl-harvest")
    parser.add_argument("--skip-doctor", action="store_true")
    args = parser.parse_args()

    load_dotenv()
    user = os.environ.get("BL_USERNAME", "").strip()
    pwd = os.environ.get("BL_PASSWORD", "").strip()
    if args.login and (not user or not pwd):
        print("ERROR: --login requires BL_USERNAME and BL_PASSWORD in .env", file=sys.stderr)
        sys.exit(1)

    if not args.skip_doctor:
        try:
            fleet_doctor_ok()
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            sys.exit(1)

    lease = ""
    try:
        lease = fleet_acquire(args.owner, profile=BL_PROFILE, new_window=True)
        if args.login:
            token, auth = login_via_fleet(lease, user, pwd)
        else:
            try:
                token, auth = harvest_bl_token(lease)
            except RuntimeError:
                token, auth = "", {}
            reader = jwt_is_reader(token, auth.get("name") if isinstance(auth, dict) else None)
            if not reader or not _catalogue_ui_logged_in(lease):
                if not user or not pwd:
                    raise RuntimeError("BL session is anonymous and .env has no BL_USERNAME/BL_PASSWORD")
                token, auth = ensure_reader_session(lease, user, pwd)
        ok, _ = verify_bl_token_http(token)
        if not ok:
            print("ERROR: HTTP verify failed after harvest", file=sys.stderr)
            sys.exit(1)
        if not jwt_is_reader(token, auth.get("name") if isinstance(auth, dict) else None):
            print("ERROR: BL harvest did not produce a reader JWT", file=sys.stderr)
            sys.exit(1)

        LEASE_FILE.write_text(lease + "\n", encoding="utf-8")
        if args.no_write:
            print(f"OK user={auth.get('name')} token_len={len(token)} (not written)")
        else:
            _write_bearer(token)
            print(f"OK user={auth.get('name')} updated BL_BEARER_TOKEN ({len(token)} chars)")
            print(f"Wrote lease → {LEASE_FILE}")
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        if lease and not args.keep_lease:
            fleet_release(lease)


if __name__ == "__main__":
    main()
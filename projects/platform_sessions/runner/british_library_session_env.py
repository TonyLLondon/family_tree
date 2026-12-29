#!/usr/bin/env python3
"""Export BL_SESSION_BEARER — projects/platform_sessions/british_library/AGENTS.md"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

import _bootstrap  # noqa: F401
from _bootstrap import REPO_ROOT
from british_library_session_fleet import (  # noqa: E402
    BL_PROFILE,
    LEASE_FILE,
    _catalogue_ui_logged_in,
    ensure_reader_session,
    fleet_acquire,
    fleet_doctor_ok,
    fleet_release,
    harvest_bl_token,
    jwt_is_reader,
    load_dotenv,
    login_via_fleet,
)

BL_SEARCH = REPO_ROOT / "scripts" / "bl_search.py"


def main() -> None:
    parser = argparse.ArgumentParser(description="Export BL_SESSION_BEARER from fleet profile")
    parser.add_argument("--owner", default="family-tree-bl-env")
    parser.add_argument("--keep-lease", action="store_true")
    parser.add_argument("--skip-doctor", action="store_true")
    parser.add_argument("--login", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()

    if not args.skip_doctor:
        try:
            fleet_doctor_ok()
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            sys.exit(1)

    lease = ""
    try:
        lease = fleet_acquire(args.owner, profile=BL_PROFILE, new_window=False)
        load_dotenv()
        user = os.environ.get("BL_USERNAME", "").strip()
        pwd = os.environ.get("BL_PASSWORD", "").strip()
        try:
            if args.login:
                if not user or not pwd:
                    print("ERROR: --login requires BL_USERNAME and BL_PASSWORD in .env", file=sys.stderr)
                    sys.exit(1)
                token, auth = login_via_fleet(lease, user, pwd)
            else:
                try:
                    token, auth = harvest_bl_token(lease)
                except RuntimeError:
                    token, auth = "", {}
                reader = jwt_is_reader(token, auth.get("name") if isinstance(auth, dict) else None)
                if not reader or not _catalogue_ui_logged_in(lease):
                    if not user or not pwd:
                        print("ERROR: BL session is anonymous and .env has no BL_USERNAME/BL_PASSWORD", file=sys.stderr)
                        sys.exit(1)
                    token, auth = ensure_reader_session(lease, user, pwd)
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            sys.exit(1)

        if not jwt_is_reader(token, auth.get("name") if isinstance(auth, dict) else None):
            print("ERROR: BL harvest did not produce a reader JWT", file=sys.stderr)
            sys.exit(1)

        LEASE_FILE.write_text(lease + "\n", encoding="utf-8")
        if not args.quiet:
            print(
                f"# user={auth.get('name')} token_len={len(token)} lease={LEASE_FILE}",
                file=sys.stderr,
            )
        print(f"export BL_SESSION_BEARER={token!r}")

        if args.check:
            os.environ["BL_SESSION_BEARER"] = token
            proc = subprocess.run(
                [sys.executable, str(BL_SEARCH), "check"],
                cwd=REPO_ROOT,
                check=False,
            )
            sys.exit(proc.returncode)
    finally:
        if lease and not args.keep_lease:
            fleet_release(lease)


if __name__ == "__main__":
    main()
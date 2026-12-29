#!/usr/bin/env python3
"""Export FS_SESSION_BEARER — projects/platform_sessions/familysearch/AGENTS.md"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

import _bootstrap  # noqa: F401
from _bootstrap import REPO_ROOT
from familysearch_session_fleet import (  # noqa: E402
    LEASE_FILE,
    PROFILE,
    fleet_acquire,
    fleet_doctor_ok,
    fleet_release,
    harvest_from_profile,
    load_dotenv,
    login_via_fleet,
)

FS_SEARCH = REPO_ROOT / "scripts" / "fs_search.py"


def main() -> None:
    parser = argparse.ArgumentParser(description="Export FS_SESSION_BEARER from fleet profile")
    parser.add_argument("--owner", default="family-tree-fs-env")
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
        lease = fleet_acquire(args.owner, profile=PROFILE, new_window=False)
        if args.login:
            load_dotenv()
            user = os.environ.get("FS_USERNAME", "").strip()
            pwd = os.environ.get("FS_PASSWORD", "").strip()
            if not user or not pwd:
                print("ERROR: --login requires FS_USERNAME and FS_PASSWORD in .env", file=sys.stderr)
                sys.exit(1)
            token, auth = login_via_fleet(lease, user, pwd)
        else:
            try:
                token, auth = harvest_from_profile(lease)
            except RuntimeError as exc:
                print(f"ERROR: {exc}", file=sys.stderr)
                print("Hint: scripts/fs_session_env.sh --login --check", file=sys.stderr)
                sys.exit(1)

        LEASE_FILE.write_text(lease + "\n", encoding="utf-8")
        if not args.quiet:
            print(
                f"# user={auth.get('name')} token_len={len(token)} lease={LEASE_FILE}",
                file=sys.stderr,
            )
        print(f"export FS_SESSION_BEARER={token!r}")

        if args.check:
            os.environ["FS_SESSION_BEARER"] = token
            proc = subprocess.run(
                [sys.executable, str(FS_SEARCH), "check"],
                cwd=REPO_ROOT,
                check=False,
            )
            sys.exit(proc.returncode)
    finally:
        if lease and not args.keep_lease:
            fleet_release(lease)


if __name__ == "__main__":
    main()
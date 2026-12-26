#!/usr/bin/env python3
"""
Print `export FS_SESSION_BEARER=…` from the browser-fleet familysearch profile.

Does not write scripts/fs_search.py. Use when embedded fleet has no HTTP :9477
(token-fleet unavailable).

  eval "$(scripts/fs_session_env.sh)"
  scripts/fs_session_env.sh --check
  scripts/fs_session_env.sh --login --check   # .env credentials if profile logged out

See policies/familysearch-session-harvest.md
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
FS_SEARCH = REPO_ROOT / "scripts" / "fs_search.py"

# Import sibling module (scripts/ is not a package).
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from fs_session_fleet import (  # noqa: E402
    LEASE_FILE,
    fleet_acquire,
    fleet_doctor_ok,
    fleet_release,
    harvest_from_profile,
    load_dotenv,
    login_via_fleet,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export FS_SESSION_BEARER from fleet familysearch profile",
    )
    parser.add_argument("--owner", default="family-tree-fs-env", help="fleet_acquire owner")
    parser.add_argument("--keep-lease", action="store_true", help="Skip fleet_release")
    parser.add_argument("--skip-doctor", action="store_true")
    parser.add_argument(
        "--login",
        action="store_true",
        help="Run logout + .env login in profile when harvest fails",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Run fs_search.py check after printing export (needs .venv)",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Only print export line (no stderr hints)",
    )
    args = parser.parse_args()

    if not args.skip_doctor:
        try:
            fleet_doctor_ok()
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            sys.exit(1)

    lease = ""
    try:
        lease = fleet_acquire(args.owner, new_window=False)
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
                print(
                    "Hint: scripts/fs_session_env.sh --login --check",
                    file=sys.stderr,
                )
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
#!/usr/bin/env python3
"""
Refresh FamilySearch CLI session (fssessionid → FS_BEARER_TOKEN) via browser-fleet.

Requires:
  - Repo root .env with FS_USERNAME and FS_PASSWORD (see .env.example)
  - MCPBundles signed in; `mcpbundles local call browser-fleet fleet_doctor` → ok
  - Chrome profile: familysearch

Usage:
  .venv/bin/python scripts/fs_session_harvest.py
  .venv/bin/python scripts/fs_session_harvest.py --no-write --keep-lease

Preferred when you only need env (no git write):
  scripts/fs_session_env.sh --login --check

See policies/familysearch-session-harvest.md and research/browser-fleet.md
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
FS_SEARCH = REPO_ROOT / "scripts" / "fs_search.py"

sys.path.insert(0, str(REPO_ROOT / "scripts"))
from fs_session_fleet import (  # noqa: E402
    LEASE_FILE,
    fleet_acquire,
    fleet_doctor_ok,
    fleet_release,
    load_dotenv,
    login_via_fleet,
    verify_token_http,
)


def _write_bearer(token: str) -> None:
    text = FS_SEARCH.read_text(encoding="utf-8")
    new_text, n = re.subn(
        r'FS_BEARER_TOKEN = "[^"]*"',
        f'FS_BEARER_TOKEN = "{token}"',
        text,
        count=1,
    )
    if n != 1:
        print("ERROR: could not patch FS_BEARER_TOKEN in fs_search.py", file=sys.stderr)
        sys.exit(1)
    FS_SEARCH.write_text(new_text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Harvest FamilySearch fssessionid via browser-fleet")
    parser.add_argument("--no-write", action="store_true", help="Do not update fs_search.py")
    parser.add_argument("--keep-lease", action="store_true", help="Do not fleet_release")
    parser.add_argument("--owner", default="family-tree-fs-harvest", help="fleet_acquire owner")
    parser.add_argument("--skip-doctor", action="store_true", help="Skip fleet_doctor preflight")
    parser.add_argument(
        "--no-logout",
        action="store_true",
        help="Skip logout URL before login (default is logout first)",
    )
    args = parser.parse_args()

    load_dotenv()
    import os

    user = os.environ.get("FS_USERNAME", "").strip()
    pwd = os.environ.get("FS_PASSWORD", "").strip()
    if not user or not pwd:
        print("ERROR: FS_USERNAME and FS_PASSWORD required in .env", file=sys.stderr)
        sys.exit(1)

    if not args.skip_doctor:
        try:
            fleet_doctor_ok()
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            sys.exit(1)

    lease = ""
    try:
        lease = fleet_acquire(args.owner, new_window=True)
        token, auth = login_via_fleet(
            lease,
            user,
            pwd,
            logout_first=not args.no_logout,
        )
        ok, _ = verify_token_http(token)
        if not ok:
            print("ERROR: HTTP verify failed after login", file=sys.stderr)
            sys.exit(1)

        LEASE_FILE.write_text(lease + "\n", encoding="utf-8")
        if args.no_write:
            print(f"OK user={auth.get('name')} token_len={len(token)} (not written)")
        else:
            _write_bearer(token)
            print(f"OK user={auth.get('name')} updated FS_BEARER_TOKEN ({len(token)} chars)")
            print(f"Wrote lease → {LEASE_FILE}")
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        if lease and not args.keep_lease:
            fleet_release(lease)


if __name__ == "__main__":
    main()
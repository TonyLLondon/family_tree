#!/usr/bin/env python3
"""
Refresh FamilySearch CLI session (fssessionid → FS_BEARER_TOKEN) via browser-fleet.

Requires:
  - Repo root .env with FS_USERNAME and FS_PASSWORD (see .env.example)
  - MCPBundles signed in; `mcpbundles local call browser-fleet fleet_doctor` → ok
    (embedded fleet is fine; standalone `browser-fleet serve` is not required)
  - Chrome profile: familysearch

Usage:
  .venv/bin/python scripts/fs_session_harvest.py
  .venv/bin/python scripts/fs_session_harvest.py --no-write --keep-lease

See policies/familysearch-session-harvest.md and research/browser-fleet.md
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
FS_SEARCH = REPO_ROOT / "scripts" / "fs_search.py"
LOGIN_URL = "https://www.familysearch.org/auth/familysearch/login?lang=en"
LEASE_FILE = Path("/tmp/fs-lease.txt")
MCP = ("mcpbundles", "local", "call", "browser-fleet")


def _load_dotenv() -> None:
    env_path = REPO_ROOT / ".env"
    if not env_path.is_file():
        print(f"ERROR: missing {env_path} (copy .env.example)", file=sys.stderr)
        sys.exit(1)
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def _fleet(tool: str, payload: dict) -> dict:
    proc = subprocess.run(
        [*MCP, tool, json.dumps(payload)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        print(proc.stderr or proc.stdout, file=sys.stderr)
        sys.exit(1)
    outer = json.loads(proc.stdout)
    inner = json.loads(outer["content_text"])
    if not inner.get("ok", True) and inner.get("error"):
        print(f"ERROR: {tool}: {inner['error']}", file=sys.stderr)
        sys.exit(1)
    return inner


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


def _doctor_ok() -> None:
    doc = _fleet("fleet_doctor", {})
    if doc.get("ok") is False:
        print(
            "ERROR: fleet_doctor failed — see research/browser-fleet.md (connect browser-fleet MCP in MCPBundles)",
            file=sys.stderr,
        )
        sys.exit(1)
    server = doc.get("server") or {}
    if server and not server.get("reachable"):
        print("ERROR: fleet server not reachable — see research/browser-fleet.md", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Harvest FamilySearch fssessionid via browser-fleet")
    parser.add_argument("--no-write", action="store_true", help="Do not update fs_search.py")
    parser.add_argument("--keep-lease", action="store_true", help="Do not fleet_release")
    parser.add_argument("--owner", default="family-tree-fs-harvest", help="fleet_acquire owner tag")
    parser.add_argument("--skip-doctor", action="store_true", help="Skip fleet_doctor preflight")
    args = parser.parse_args()

    _load_dotenv()
    if not args.skip_doctor:
        _doctor_ok()
    user = os.environ.get("FS_USERNAME", "").strip()
    pwd = os.environ.get("FS_PASSWORD", "").strip()
    if not user or not pwd:
        print("ERROR: FS_USERNAME and FS_PASSWORD required in .env", file=sys.stderr)
        sys.exit(1)

    acq = _fleet(
        "fleet_acquire",
        {"owner": args.owner, "profile": "familysearch", "new_window": True},
    )
    lease = str(acq.get("lease_token") or "").strip()
    if not lease:
        print("ERROR: acquire returned no lease_token", file=sys.stderr)
        sys.exit(1)

    try:
        _fleet(
            "fleet_navigate",
            {
                "lease_token": lease,
                "url": LOGIN_URL,
                "wait_until": "load",
                "timeout_ms": 90_000,
            },
        )
        time.sleep(1)

        login_fn = f"""() => {{
          function setVal(el, value) {{
            if (!el) return false;
            const desc = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'value');
            if (desc && desc.set) desc.set.call(el, value);
            el.dispatchEvent(new Event('input', {{ bubbles: true }}));
            el.dispatchEvent(new Event('change', {{ bubbles: true }}));
            return true;
          }}
          const u = document.querySelector('input[name=username]') || document.querySelector('input[type=text]');
          const p = document.querySelector('input[type=password]');
          const okU = setVal(u, {json.dumps(user)});
          const okP = setVal(p, {json.dumps(pwd)});
          const form = document.querySelector('form');
          if (form) form.requestSubmit();
          return {{ okU, okP, submitted: !!form }};
        }}"""
        sub = _fleet("fleet_evaluate", {"lease_token": lease, "function": login_fn})
        body = sub.get("value") or {}
        if not body.get("okU") or not body.get("okP"):
            print(f"ERROR: login form not filled: {body}", file=sys.stderr)
            sys.exit(1)
        time.sleep(6)

        probe = _fleet(
            "fleet_evaluate",
            {
                "lease_token": lease,
                "function": """async () => {
                  const r = await fetch(
                    'https://www.familysearch.org/platform/users/current',
                    { credentials: 'include' }
                  );
                  let name = null;
                  if (r.status === 200) {
                    const j = await r.json();
                    const u = j.users && j.users[0];
                    name = u && (u.contactName || u.displayName);
                  }
                  return { status: r.status, name };
                }""",
            },
        )
        auth = probe.get("value") or {}
        if auth.get("status") != 200:
            print(f"ERROR: not authenticated after login: {auth}", file=sys.stderr)
            sys.exit(1)

        tok = _fleet(
            "fleet_evaluate",
            {
                "lease_token": lease,
                "function": """() => document.cookie.split(';').map(s => s.trim())
                  .find(s => s.startsWith('fssessionid='))
                  ?.slice('fssessionid='.length)""",
            },
        )
        token = (tok.get("value") or "").strip()
        if not token:
            print("ERROR: no fssessionid cookie", file=sys.stderr)
            sys.exit(1)

        LEASE_FILE.write_text(lease + "\n", encoding="utf-8")
        if args.no_write:
            print(f"OK user={auth.get('name')} token_len={len(token)} (not written)")
        else:
            _write_bearer(token)
            print(f"OK user={auth.get('name')} updated FS_BEARER_TOKEN ({len(token)} chars)")
            print(f"Wrote lease → {LEASE_FILE}")
    finally:
        if not args.keep_lease:
            _fleet("fleet_release", {"lease_token": lease})


if __name__ == "__main__":
    main()
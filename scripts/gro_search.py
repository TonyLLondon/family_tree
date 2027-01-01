#!/usr/bin/env python3
"""General Register Office (GRO) — birth/marriage/death index (gro.gov.uk).

The **online index** (including mother's maiden name on births, 1837–1934) requires a
**free GRO account** (search redirects to ``Login.asp``). GRO [terms](https://www.gro.gov.uk/gro/content/certificates/terms_conditions.asp)
forbid searching **through automated means**. This script does **not** automate the
index; use ``check`` for vault diagnostics and search the site manually.

Volunteer indexes without maiden names: FreeBMD (``robots.txt`` disallows its search
to many agents — not scripted here). Paid certificates: GRO certificate ordering UI.

    .venv/bin/python scripts/gro_search.py check

Policy: policies/automated-source-access.md.
"""
from __future__ import annotations

import argparse
import sys
import urllib.request

INDEX_URL = "https://www.gro.gov.uk/gro/content/certificates/indexes_search.asp"
LOGIN_HINT = "Login.asp"

REFUSAL_MSG = """GRO index search is not automated in this vault.

Why:
  • A free GRO account is required (unauthenticated requests redirect to login).
  • GRO terms restrict automated searching.

For mother's maiden name on a birth (1837–1934), use the official index at:
  https://www.gro.gov.uk/gro/content/certificates/indexes_search.asp

Record the district, volume and page in the corpus; order a certificate through GRO if needed.
"""


def cmd_check(_args: argparse.Namespace) -> None:
    req = urllib.request.Request(
        INDEX_URL,
        headers={"User-Agent": "family-tree-research"},
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            final = resp.geturl()
            body = resp.read(2000).decode("utf-8", "replace")
    except Exception as exc:
        print({"ok": False, "error": str(exc)})
        return
    needs_login = LOGIN_HINT.lower() in final.lower() or LOGIN_HINT.lower() in body.lower()
    print(
        {
            "ok": True,
            "final_url": final,
            "account_required": needs_login,
            "automated_search": False,
            "note": "Use manual GRO login for index queries; do not script searches.",
        }
    )


def cmd_search(_args: argparse.Namespace) -> None:
    print(REFUSAL_MSG.strip(), file=sys.stderr)
    sys.exit(2)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="Confirm login gate (no credentials used)").set_defaults(
        func=cmd_check
    )
    sub.add_parser(
        "search",
        help="Print why GRO index is not scripted (exits 2)",
    ).set_defaults(func=cmd_search)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
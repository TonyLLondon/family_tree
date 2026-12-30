#!/usr/bin/env python3
"""DIGAR (dea.digar.ee) — Estonian newspaper search and issue PDFs.

    .venv/bin/python scripts/digar_search.py search "Stump" [--publication revalschezeitung] [--page 1]
    .venv/bin/python scripts/digar_search.py pdf revalschezeitung19080123 -o issue.pdf
    .venv/bin/python scripts/digar_search.py pdf --date 19080123 -o issue.pdf

See policies/automated-source-access.md § DIGAR. Browser-fleet; one action per run, 10 s apart.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _veridian  # noqa: E402
import fleet_browser  # noqa: E402

HOST = "dea.digar.ee"


def cmd_search(args: argparse.Namespace) -> None:
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("digar", profile="digar") as browser:
        print(
            _veridian.run_search(
                browser,
                HOST,
                args.query,
                page=args.page,
                publication=args.publication,
            )
        )


def cmd_pdf(args: argparse.Namespace) -> None:
    oid = args.oid
    if args.date:
        oid = _veridian.reval_oid(args.date)
    if not oid:
        raise SystemExit("Provide oid or --date YYYYMMDD")
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("digar", profile="digar") as browser:
        _veridian.run_pdf(browser, HOST, oid, args.output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.add_argument(
        "--publication",
        help="Limit to one Veridian oid, e.g. revalschezeitung",
    )
    sea.add_argument("--page", type=int, default=1)
    sea.set_defaults(func=cmd_search)

    pdf = sub.add_parser("pdf")
    pdf.add_argument("oid", nargs="?", help="Veridian oid, e.g. revalschezeitung19080123")
    pdf.add_argument("--date", help="Revalsche Zeitung issue date YYYYMMDD")
    pdf.add_argument("-o", "--output", required=True)
    pdf.set_defaults(func=cmd_pdf)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
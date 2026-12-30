#!/usr/bin/env python3
"""Swiss newspaper portal e-newspaperarchives.ch (Veridian).

    eval "$(scripts/export_cloudflare_solver_env.sh)"
    .venv/bin/python scripts/enewspaper_search.py warmup
    .venv/bin/python scripts/enewspaper_search.py check
    .venv/bin/python scripts/enewspaper_search.py search "Stump"
    .venv/bin/python scripts/enewspaper_search.py pdf OID -o issue.pdf

See policies/automated-source-access.md § e-newspaperarchives.ch.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _veridian  # noqa: E402
import fleet_browser  # noqa: E402
import fleet_challenges  # noqa: E402

HOST = "www.e-newspaperarchives.ch"


def cmd_check(args: argparse.Namespace) -> None:
    """Report Cloudflare state on profile ``enewspaper`` (no search)."""
    fleet_browser.PAUSE = 0
    with fleet_browser.Browser("enewspaper", profile="enewspaper") as browser:
        browser.resize(1440, 900)
        browser.focus()
        browser.navigate(f"https://{HOST}/?l={args.lang}", settle=False)
        browser.wait(6)
        browser.focus()
        from fleet_challenges import settle_page

        settle_page(
            browser.lease,
            timeout_sec=45,
            anticf_host=_veridian.anticf_host_for(HOST),
            focus=True,
        )
        state = browser.evaluate(fleet_challenges.JS_PAGE_STATE) or {}
        report = {
            "cf_clearance": _veridian.has_cf_clearance(browser),
            "title": state.get("title"),
            "managed_challenge": bool(
                state.get("hasChallengePlatform") and state.get("hasCfTurnstileInput")
            ),
            "turnstile_widget_visible": bool(state.get("turnstileIframe") or state.get("turnstileKey")),
            "capsolver_key_set": bool(fleet_challenges.capsolver_key_optional()),
            "cloudflare_proxy_set": bool(fleet_challenges.cloudflare_proxy()),
        }
        print(json.dumps(report, indent=2))


def cmd_warmup(args: argparse.Namespace) -> None:
    """Home URL + full Cloudflare settle (AntiCloudflareTask when env is set)."""
    fleet_browser.PAUSE = 0
    with fleet_browser.Browser("enewspaper", profile="enewspaper") as browser:
        browser.resize(1440, 900)
        browser.focus()
        kw = _veridian.navigate_kw_for_host(HOST)
        kw["raise_on_settle_fail"] = False
        browser.navigate(f"https://{HOST}/?l={args.lang}", **kw)
        cleared = _veridian.has_cf_clearance(browser)
        state = browser.evaluate(fleet_challenges.JS_PAGE_STATE) or {}
        print(
            json.dumps(
                {
                    "cf_clearance": cleared,
                    "title": state.get("title"),
                    "href": state.get("href"),
                    "capsolver_key_set": bool(fleet_challenges.capsolver_key_optional()),
                    "cloudflare_proxy_set": bool(fleet_challenges.cloudflare_proxy()),
                },
                indent=2,
            )
        )
        if not cleared:
            raise SystemExit("Warmup did not obtain cf_clearance; run export_cloudflare_solver_env.sh or retry later.")


def cmd_search(args: argparse.Namespace) -> None:
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("enewspaper", profile="enewspaper") as browser:
        print(
            _veridian.run_search(
                browser,
                HOST,
                args.query,
                lang=args.lang,
                page=args.page,
                publication=args.publication,
            )
        )


def cmd_pdf(args: argparse.Namespace) -> None:
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("enewspaper", profile="enewspaper") as browser:
        _veridian.run_pdf(browser, HOST, args.oid, args.output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    chk = sub.add_parser("check", help="Cloudflare / cookie diagnostic for profile enewspaper")
    chk.add_argument("--lang", default="de", choices=("de", "en", "fr", "it"))
    chk.set_defaults(func=cmd_check)

    warm = sub.add_parser("warmup", help="Obtain cf_clearance on profile enewspaper")
    warm.add_argument("--lang", default="de", choices=("de", "en", "fr", "it"))
    warm.set_defaults(func=cmd_warmup)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.add_argument("--publication", help="Limit search to one newspaper oid on its publication page")
    sea.add_argument("--lang", default="de", choices=("de", "en", "fr", "it"))
    sea.add_argument("--page", type=int, default=1)
    sea.set_defaults(func=cmd_search)

    pdf = sub.add_parser("pdf")
    pdf.add_argument("oid")
    pdf.add_argument("-o", "--output", required=True)
    pdf.set_defaults(func=cmd_pdf)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
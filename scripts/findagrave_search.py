#!/usr/bin/env python3
"""Find a Grave — memorial name search (findagrave.com).

Many networks get **HTTP 403** on plain requests; browser-fleet profile ``findagrave``
usually reaches the memorial search UI. ``robots.txt`` allows ``Content-Signal:
search=yes`` for generic crawlers (AI bot user agents are disallowed). No login for
search summaries.

    .venv/bin/python scripts/findagrave_search.py check
    .venv/bin/python scripts/findagrave_search.py search --last-name Knecht --first-name George --country 2

Policy: policies/automated-source-access.md. Finding aid only.
"""
from __future__ import annotations

import argparse
import sys
import time
from urllib.parse import urlencode

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
BASE = "https://www.findagrave.com"
HOST = "www.findagrave.com"

JS_READ_SEARCH = r"""() => {
  const t = (document.body && document.body.innerText) || '';
  if (/Just a moment|you have been blocked|Access denied/i.test(t)) {
    return 'REFUSAL:' + t.slice(0, 400);
  }
  const m = t.match(/([\d,]+)\s+matching records? found/i);
  let out = m ? m[0] : (t.includes('No memorials matched') ? '0 matching records' : 'Results');
  const links = [...document.querySelectorAll('a[href*="/memorial/"]')];
  const lines = [];
  const seen = new Set();
  for (const a of links) {
    const href = a.getAttribute('href') || '';
    const mm = href.match(/\/memorial\/(\d+)\/([^/?#]+)/);
    if (!mm || seen.has(mm[1])) continue;
    seen.add(mm[1]);
    const card = a.closest('li, article, [class*=memorial]') || a.parentElement;
    const block = (card && card.innerText) || a.innerText || '';
    const birth = block.match(/Birth[^\d]*(\d{4}|\d{1,2}\s+\w+\s+\d{4})/i)?.[1] || '';
    const death = block.match(/Death[^\d]*(\d{4}|\d{1,2}\s+\w+\s+\d{4})/i)?.[1] || '';
    const slug = decodeURIComponent(mm[2].replace(/-/g, ' '));
    lines.push(
      (slug || a.innerText.trim().slice(0, 60)) +
      (birth || death ? ' | b.' + (birth || '?') + ' d.' + (death || '?') : '') +
      ' | ' + location.origin + href.split('?')[0] + ' (ID ' + mm[1] + ')'
    );
    if (lines.length >= 25) break;
  }
  if (lines.length) out += '\n\n' + lines.join('\n');
  return out + '\nURL: ' + location.href;
}"""


def build_url(
    last: str,
    first: str = "",
    *,
    country_id: str = "",
    birth_year: str = "",
    death_year: str = "",
    page: int = 1,
) -> str:
    params: dict[str, str] = {"lastname": last.strip()}
    if first.strip():
        params["firstname"] = first.strip()
    if country_id:
        params["countryId"] = country_id
    if birth_year:
        params["birthyear"] = birth_year
    if death_year:
        params["deathyear"] = death_year
    if page > 1:
        params["page"] = str(page)
    return f"{BASE}/memorial/search?" + urlencode(params)


def run_search(browser: Browser, url: str) -> str:
    browser.resize(1440, 900)
    browser.navigate(
        url,
        settle=True,
        settle_timeout_sec=90,
        anticf_host=HOST,
        raise_on_settle_fail=False,
    )
    for _ in range(20):
        time.sleep(1)
        text = browser.evaluate(JS_READ_SEARCH)
        if text.startswith("REFUSAL:"):
            sys.exit(text)
        if text and ("matching record" in text.lower() or "/memorial/" in text):
            return text
    sys.exit("Empty or slow Find a Grave search page.")


def cmd_check(_args: argparse.Namespace) -> None:
    fleet_browser.PAUSE = 0
    url = build_url("Smith", first="John", country_id="2")
    with Browser("findagrave-check", profile="findagrave") as browser:
        browser.resize(1440, 900)
        browser.navigate(
            url,
            settle=True,
            settle_timeout_sec=60,
            anticf_host=HOST,
            raise_on_settle_fail=False,
        )
        time.sleep(2)
        print(
            {
                "ok": True,
                "title": browser.evaluate("() => document.title"),
                "href": browser.evaluate("() => location.href"),
            }
        )


def cmd_search(args: argparse.Namespace) -> None:
    if not args.last_name.strip():
        sys.exit("Need --last-name (or positional surname).")
    url = build_url(
        args.last_name,
        args.first_name or "",
        country_id=args.country or "",
        birth_year=args.birth_year or "",
        death_year=args.death_year or "",
        page=args.page or 1,
    )
    with Browser("findagrave", profile="findagrave") as browser:
        print(run_search(browser, url))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check", help="Memorial search reachability").set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="Name search (one page per run)")
    sea.add_argument("last_name", nargs="?", default="")
    sea.add_argument("--last-name", dest="last_name_opt")
    sea.add_argument("--first-name", default="")
    sea.add_argument("--country", help="Country ID (e.g. 2 = England)")
    sea.add_argument("--birth-year", metavar="YEAR")
    sea.add_argument("--death-year", metavar="YEAR")
    sea.add_argument("--page", type=int, default=1)
    sea.set_defaults(func=cmd_search)

    args = parser.parse_args()
    if getattr(args, "last_name_opt", None):
        args.last_name = args.last_name_opt
    args.func(args)


if __name__ == "__main__":
    main()
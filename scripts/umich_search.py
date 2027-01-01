#!/usr/bin/env python3
"""University of Michigan library catalog (search.lib.umich.edu).

Plain ``curl`` returns Cloudflare **403**. Profile ``umich``; scrape search results
after settle (same class as other Next.js / Primo front-ends).

    .venv/bin/python scripts/umich_search.py check
    .venv/bin/python scripts/umich_search.py search Saginean
    .venv/bin/python scripts/umich_search.py search "Raffi taregirk"

Policy: policies/automated-source-access.md, policies/browser-checks.md.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
HOST = "search.lib.umich.edu"
BASE = f"https://{HOST}"
UA = "Mozilla/5.0 (compatible; family-tree-research/1.0)"
PROFILE = "umich"
CF_MARKERS = ("Just a moment", "Performing security verification")
REFUSE = "Refused: search.lib.umich.edu browser check not cleared — stop and report."

JS_RESULTS = r"""() => {
  const t = document.body.innerText || '';
  if (/Just a moment|Performing security verification/i.test(t)) return 'BROWSER_CHECK';
  const rows = [];
  for (const a of document.querySelectorAll('a[href*="/catalog/record/"], a[href*="fulfillment"], a[href*="discovery"]')) {
    const h = a.href || '';
    const label = (a.innerText || '').replace(/\s+/g, ' ').trim();
    if (label.length < 4) continue;
    rows.push(h + '\t' + label.slice(0, 120));
    if (rows.length >= 25) break;
  }
  const count = (t.match(/(\d+)\s+results?/i) || t.match(/Showing\s+[\d–-]+\s+of\s+(\d+)/i) || [])[0] || '';
  let out = (document.title || '') + '\n';
  if (count) out += count + '\n\n';
  if (rows.length) out += rows.join('\n');
  else out += t.replace(/\s+/g, ' ').trim().slice(0, 4500);
  return out + '\nURL: ' + location.href;
}"""


def http_status(url: str) -> int:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def cmd_check(_args: argparse.Namespace) -> None:
    url = f"{BASE}/catalog?query=test"
    print(f"search.lib.umich.edu (curl): HTTP {http_status(url)}")


def cmd_search(args: argparse.Namespace) -> None:
    from fleet_browser_retry import poll_evaluate, retry_after_browser_check

    url = f"{BASE}/catalog?" + urllib.parse.urlencode({"query": args.query.strip()})
    with Browser("umich-search", profile=PROFILE) as browser:
        browser.resize(1440, 900)
        browser.navigate(
            url,
            settle=True,
            settle_timeout_sec=90,
            anticf_host=HOST,
            raise_on_settle_fail=False,
        )
        retry_after_browser_check(
            browser,
            url,
            anticf_host=HOST,
            site_markers=CF_MARKERS,
            refuse_message=REFUSE,
        )

        def ready(text) -> bool:
            if not isinstance(text, str) or text == "BROWSER_CHECK":
                return False
            return bool(
                re.search(r"\d+\s+results?", text, re.I)
                or "/catalog/record/" in text
                or len(text) > 400
            )

        print(
            poll_evaluate(
                browser,
                url,
                JS_RESULTS,
                anticf_host=HOST,
                site_markers=CF_MARKERS,
                refuse_message=REFUSE,
                ready=ready,
            )
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="U-M library catalog search.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="curl HTTP status").set_defaults(func=cmd_check)
    sea = sub.add_parser("search", help="Keyword search")
    sea.add_argument("query")
    sea.set_defaults(func=cmd_search)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
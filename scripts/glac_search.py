#!/usr/bin/env python3
"""Glendale Library, Arts & Culture — BiblioCommons OPAC (glac.bibliocommons.com).

Plain ``curl`` often returns **202** with an empty or non-catalog body; search
results render in the browser (profile ``glac``). **10 s** between runs.

    .venv/bin/python scripts/glac_search.py check
    .venv/bin/python scripts/glac_search.py search Saginian
    .venv/bin/python scripts/glac_search.py search Handisatesnere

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
HOST = "glac.bibliocommons.com"
BASE = f"https://{HOST}"
UA = "Mozilla/5.0 (compatible; family-tree-research/1.0)"

JS_RESULTS = r"""() => {
  const t = document.body.innerText || '';
  if (/Just a moment|Performing security verification/i.test(t)) return 'BROWSER_CHECK';
  const m = t.match(/(\d+) to (\d+) of (\d+) result/);
  if (!m) {
    const none = /Nothing found for/i.test(t) ? t.slice(t.indexOf('Nothing found'), t.indexOf('Nothing found') + 800) : '';
    if (none) return none + '\nURL: ' + location.href;
    if (t.length < 200) return '';
    return t.replace(/\s+/g, ' ').trim().slice(0, 4000) + '\nURL: ' + location.href;
  }
  const start = t.indexOf(m[0]);
  const end = t.indexOf("Didn't find what you're looking for", start);
  const block = t.slice(start, end > start ? end : start + 2200);
  return block.trim() + '\nURL: ' + location.href;
}"""


def http_status(url: str) -> tuple[int, int]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, len(resp.read())
    except urllib.error.HTTPError as exc:
        body = exc.read() if exc.fp else b""
        return exc.code, len(body)


def search_url(query: str) -> str:
    return f"{BASE}/v2/search?" + urllib.parse.urlencode(
        {"query": query, "searchType": "smart"}
    )


def cmd_check(_args: argparse.Namespace) -> None:
    url = search_url("test")
    code, size = http_status(url)
    print(f"glac.bibliocommons.com (curl): HTTP {code}, {size} bytes (use browser for hits)")


def cmd_search(args: argparse.Namespace) -> None:
    url = search_url(args.query)
    with Browser("glac-search", profile="glac") as browser:
        browser.resize(1440, 900)
        browser.focus()
        browser.navigate(
            url,
            settle=True,
            settle_timeout_sec=90,
            anticf_host=HOST,
            raise_on_settle_fail=False,
        )
        for _ in range(16):
            time.sleep(3)
            blob = browser.evaluate(JS_RESULTS)
            if blob == "BROWSER_CHECK":
                from fleet_challenges import settle_page

                settle_page(browser.lease, timeout_sec=90, anticf_host=HOST)
                browser.navigate(url, settle=False)
                continue
            if blob and len(blob) > 80:
                print(blob)
                return
        sys.exit("Refused: Glendale OPAC empty after wait — stop and report.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Glendale Library BiblioCommons OPAC.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    chk = sub.add_parser("check", help="curl status vs browser")
    chk.set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="Smart keyword search")
    sea.add_argument("query")
    sea.set_defaults(func=cmd_search)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
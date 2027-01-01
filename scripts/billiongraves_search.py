#!/usr/bin/env python3
"""BillionGraves — person search index (billiongraves.com).

Plain ``curl`` often gets a Cloudflare challenge; browser-fleet profile
``billiongraves`` reaches the search UI. No login required for result summaries.

    .venv/bin/python scripts/billiongraves_search.py check
    .venv/bin/python scripts/billiongraves_search.py search Knecht --first-name George

Policy: policies/automated-source-access.md. Finding aid only.
"""
from __future__ import annotations

import argparse
import sys
import time

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
HOST = "billiongraves.com"
BASE = f"https://{HOST}"

JS_READ_SEARCH = r"""() => {
  const t = (document.body && document.body.innerText) || '';
  if (/Just a moment|you have been blocked|Access denied/i.test(t)) {
    return 'REFUSAL:' + t.slice(0, 400);
  }
  const m = t.match(/Showing results for[^\n]*/i);
  let out = m ? m[0] : 'Search results';
  const blocks = t.split(/(?=\n[A-Z][^\n]{2,60}\nBorn:)/);
  const lines = [];
  for (const block of blocks) {
    if (!/Born:|Died:|Location:/.test(block)) continue;
    const name = block.trim().split('\n')[0].trim();
    const born = block.match(/Born:\s*([^\n]+)/)?.[1]?.trim() || '';
    const died = block.match(/Died:\s*([^\n]+)/)?.[1]?.trim() || '';
    const loc = block.match(/Location:\s*([^\n]+)/)?.[1]?.trim() || '';
    if (name) lines.push([name, born && 'b.' + born, died && 'd.' + died, loc].filter(Boolean).join(' | '));
    if (lines.length >= 25) break;
  }
  if (lines.length) out += '\n\n' + lines.join('\n');
  else {
    const i = t.indexOf('Showing results');
    if (i >= 0) out += '\n' + t.slice(i, i + 2000);
  }
  return out + '\nURL: ' + location.href;
}"""


def build_url(last: str, first: str = "") -> str:
    from urllib.parse import urlencode

    params: dict[str, str] = {"family_names": last.strip()}
    if first.strip():
        params["given_names"] = first.strip()
    return f"{BASE}/search/results?" + urlencode(params)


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
        if text and ("Born:" in text or "Showing results" in text):
            return text
    sys.exit("Empty or slow BillionGraves search page.")


def cmd_check(_args: argparse.Namespace) -> None:
    fleet_browser.PAUSE = 0
    with Browser("billiongraves-check", profile="billiongraves") as browser:
        browser.resize(1440, 900)
        browser.navigate(
            f"{BASE}/",
            settle=True,
            settle_timeout_sec=60,
            anticf_host=HOST,
            raise_on_settle_fail=False,
        )
        title = browser.evaluate("() => document.title")
        print({"ok": True, "title": title})


def cmd_search(args: argparse.Namespace) -> None:
    if not args.last_name.strip():
        sys.exit("Need a surname.")
    url = build_url(args.last_name, args.first_name or "")
    with Browser("billiongraves", profile="billiongraves") as browser:
        print(run_search(browser, url))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="Home / CF diagnostic").set_defaults(func=cmd_check)
    sea = sub.add_parser("search", help="Person search (one query per run)")
    sea.add_argument("last_name", help="Family name")
    sea.add_argument("--first-name", default="")
    sea.set_defaults(func=cmd_search)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
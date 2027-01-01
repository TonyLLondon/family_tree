#!/usr/bin/env python3
"""WorldCat.org — catalogue search (Next.js; results load in the browser).

Plain ``curl`` to ``search.worldcat.org`` returns **200** HTML without hit rows.
Profile ``worldcat``; dismiss the **Terms and conditions** modal, then scrape
rendered results or a ``/title/…`` record page.

    .venv/bin/python scripts/worldcat_search.py check
    .venv/bin/python scripts/worldcat_search.py search Saginean
    .venv/bin/python scripts/worldcat_search.py title 910338998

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
HOST = "search.worldcat.org"
BASE = f"https://{HOST}"
UA = "Mozilla/5.0 (compatible; family-tree-research/1.0)"

JS_ACCEPT_TERMS = r"""() => {
  if (!/Terms and conditions/.test(document.body.innerText || '')) return 'skip';
  const lab = [...document.querySelectorAll('label, span, p')].find(
    (e) => /I agree to the OCLC/i.test(e.innerText || '')
  );
  if (lab) lab.click();
  const btn = [...document.querySelectorAll('button')].find(
    (b) => /^continue$/i.test((b.innerText || '').trim())
  );
  if (btn) btn.click();
  return 'terms';
}"""

JS_REJECT_EXTRA_COOKIES = r"""() => {
  const btn = [...document.querySelectorAll('button')].find((b) =>
    /reject unnecessary cookies/i.test(b.innerText || '')
  );
  if (btn) btn.click();
}"""

JS_SEARCH_BODY = r"""() => {
  const t = document.body.innerText || '';
  const count = (t.match(/of\s+([\d,]+)\s+Results?/i) || [])[0] || '';
  const titles = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a[href*="/title/"]')) {
    const h = a.href || '';
    const label = (a.innerText || '').replace(/\s+/g, ' ').trim();
    if (!label || label.length < 4) continue;
    const key = h + '|' + label.slice(0, 40);
    if (seen.has(key)) continue;
    seen.add(key);
    titles.push(h + '\t' + label.slice(0, 120));
    if (titles.length >= 25) break;
  }
  let out = (document.title || '') + '\n';
  if (count) out += count + '\n';
  if (titles.length) out += '\n' + titles.join('\n');
  const retry = /Try your search again/i.test(t);
  if (!titles.length && !count) {
    if (retry) out += '\n(no matches)\n';
    out += '\n' + t.replace(/\s+/g, ' ').trim().slice(0, 3200);
  }
  return out + '\nURL: ' + location.href;
}"""

JS_TITLE_PAGE = r"""() => {
  const t = document.body.innerText || '';
  const hold = /Unable to find libraries on WorldCat with this item/i.test(t)
    ? 'NO_WORLDCAT_HOLDINGS'
    : (t.match(/(\d+)\s+libraries?/i) || [])[0] || '';
  return (document.title || '') + '\n\n' + t.replace(/\s+/g, ' ').trim().slice(0, 6500)
    + (hold ? '\n\n[holdings] ' + hold : '')
    + '\nURL: ' + location.href;
}"""


def http_status(url: str) -> int:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def prepare_worldcat(browser: Browser) -> None:
    browser.resize(1440, 900)
    browser.focus()
    browser.evaluate(JS_ACCEPT_TERMS)
    time.sleep(2)
    browser.evaluate(JS_ACCEPT_TERMS)
    time.sleep(2)
    browser.evaluate(JS_REJECT_EXTRA_COOKIES)
    time.sleep(1)


def wait_for_search_text(browser: Browser, *, tries: int = 18) -> str:
    for _ in range(tries):
        time.sleep(3)
        blob = browser.evaluate(JS_SEARCH_BODY)
        if not blob:
            continue
        if "/title/" in blob or re.search(r"of\s+[\d,]+\s+Results?", blob, re.I):
            return blob
        if "no matches" in blob.lower():
            return blob
    return browser.evaluate(JS_SEARCH_BODY) or ""


def cmd_check(_args: argparse.Namespace) -> None:
    url = f"{BASE}/search?q=test"
    code = http_status(url)
    print(f"search.worldcat.org (curl): HTTP {code} (body is SSR shell; hits need browser)")


def cmd_search(args: argparse.Namespace) -> None:
    url = f"{BASE}/search?q={urllib.parse.quote(args.query)}"
    with Browser("worldcat-search", profile="worldcat") as browser:
        browser.navigate(url, settle=False)
        time.sleep(6)
        prepare_worldcat(browser)
        print(wait_for_search_text(browser))


def cmd_title(args: argparse.Namespace) -> None:
    tid = args.title_id.strip().lstrip("/")
    if tid.startswith("http"):
        url = tid
    else:
        url = f"{BASE}/title/{tid}"
    with Browser("worldcat-title", profile="worldcat") as browser:
        browser.navigate(url, settle=False)
        time.sleep(6)
        prepare_worldcat(browser)
        time.sleep(12)
        print(browser.evaluate(JS_TITLE_PAGE))


def main() -> None:
    parser = argparse.ArgumentParser(description="WorldCat.org catalogue (browser).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    chk = sub.add_parser("check", help="curl HTTP status vs browser need")
    chk.set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="Keyword search")
    sea.add_argument("query")
    sea.set_defaults(func=cmd_search)

    tit = sub.add_parser("title", help="Open /title/<id> record (WorldCat title id)")
    tit.add_argument("title_id")
    tit.set_defaults(func=cmd_title)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
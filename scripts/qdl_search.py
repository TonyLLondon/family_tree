#!/usr/bin/env python3
"""Qatar Digital Library (qdl.qa) — catalogue search and archive pages.

    scripts/qdl_search.py search Persia
    scripts/qdl_search.py archive /en/archive/81055/vdc_100153828290.0x000001

Cloudflare on plain HTTP; browser-fleet. See policies/automated-source-access.md § QDL.
"""
from __future__ import annotations

import argparse
import urllib.parse

import fleet_browser

BASE = "https://www.qdl.qa"

JS_RESULTS = """() => {
  const rows = [...document.querySelectorAll('a[href*="/archive/"]')]
    .filter(a => a.innerText.trim().length > 2)
    .slice(0, 25)
    .map(a => a.href + '\\t' + a.innerText.replace(/\\s+/g, ' ').trim().slice(0, 100));
  return rows.join('\\n') || document.body.innerText.slice(0, 2500);
}"""

JS_FORM_SEARCH = """async (query) => {
  const inp = document.querySelector('input[type="search"], #edit-search, input[name="search"]');
  if (inp) {
    inp.value = query;
    inp.dispatchEvent(new Event('input', {bubbles: true}));
    const form = inp.closest('form');
    if (form) form.requestSubmit?.() || form.submit();
    else document.querySelector('button[type="submit"], .search-button')?.click();
    await new Promise(r => setTimeout(r, 5000));
  }
  const rows = [...document.querySelectorAll('a[href*="/archive/"]')]
    .filter(a => a.innerText.trim().length > 2)
    .slice(0, 25)
    .map(a => a.href + '\\t' + a.innerText.replace(/\\s+/g, ' ').trim().slice(0, 100));
  return rows.join('\\n') || document.body.innerText.slice(0, 2500);
}"""

JS_ARCHIVE = """() => {
  const t = (document.querySelector('main, .archive-record, #content') || document.body).innerText;
  return t.replace(/\\s+/g, ' ').trim().slice(0, 7000);
}"""


def search(args, browser: fleet_browser.Browser) -> None:
    q = urllib.parse.quote(args.query)
    direct = f"{BASE}/en/search/site?keys={q}"
    browser.navigate(direct)
    browser.wait(3)
    text = browser.evaluate(JS_RESULTS)
    if not text or len(text) < 40:
        browser.navigate(f"{BASE}/en/search")
        browser.wait(3)
        text = browser.evaluate(f"async () => ({JS_FORM_SEARCH})({args.query!r})")
    print(text)


def archive(args, browser: fleet_browser.Browser) -> None:
    path = args.path if args.path.startswith("/") else "/" + args.path.lstrip("/")
    url = BASE + path.split("?")[0]
    print(browser.read(url, JS_ARCHIVE, tries=12))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.set_defaults(func=search)

    arc = sub.add_parser("archive")
    arc.add_argument("path", help="Archive path or full URL")
    arc.set_defaults(func=archive)

    args = parser.parse_args()
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("qdl", profile="qdl") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
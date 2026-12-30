#!/usr/bin/env python3
"""Diplomatic Documents of Switzerland (dodis.ch) — search and document lookup.

    scripts/dodis_search.py search Stump
    scripts/dodis_search.py search Persia --lang en
    scripts/dodis_search.py doc 1997-3458

Public SPA; browser-fleet. See policies/automated-source-access.md § Dodis.
"""
from __future__ import annotations

import argparse
import re
import urllib.parse

import fleet_browser

BASE = "https://dodis.ch"

JS_SEARCH = """() => {
  const t = document.body.innerText;
  if (/blocked|Access denied/i.test(t)) return '';
  const rows = [];
  document.querySelectorAll('table tr, .result, [class*="search-result"]').forEach(tr => {
    const link = tr.querySelector('a[href*="/doc/"], a[href*="dossier"]');
    const text = tr.innerText.replace(/\\s+/g, ' ').trim();
    if (text.length > 30) rows.push(text.slice(0, 260));
  });
  if (rows.length) return rows.slice(0, 30).join('\\n');
  const people = (t.match(/Personen\\s*(\\d+)/) || [])[1];
  const docs = (t.match(/Dokumente\\s*(\\d+)/) || [])[1];
  const header = [people && 'Personen ' + people, docs && 'Dokumente ' + docs].filter(Boolean).join(' | ');
  return (header ? header + '\\n\\n' : '') + t.slice(0, 4500);
}"""

JS_DOC = """() => {
  const main = document.querySelector('main, .node-content, article') || document.body;
  const t = main.innerText.replace(/\\s+/g, ' ').trim();
  return t.length > 200 ? t.slice(0, 6000) : '';
}"""


def search(args, browser: fleet_browser.Browser) -> None:
    q = urllib.parse.quote(args.query)
    lang = args.lang.strip("/") or "en"
    url = f"{BASE}/{lang}/search?search={q}"
    alt = f"{BASE}/search/{urllib.parse.quote(args.query)}"
    text = browser.read(alt if args.legacy_path else url, JS_SEARCH, tries=20)
    print(text)


def doc(args, browser: fleet_browser.Browser) -> None:
    slug = args.id.strip()
    if re.fullmatch(r"\d{4}-\d+", slug):
        slug = f"doc/{slug}"
    if not slug.startswith("doc/") and not slug.startswith("node/"):
        slug = f"doc/{slug}"
    url = f"{BASE}/en/{slug}"
    print(browser.read(url, JS_DOC, tries=15))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.add_argument("--lang", default="en")
    sea.add_argument("--legacy-path", action="store_true", help="Use dodis.ch/search/QUERY path")
    sea.set_defaults(func=search)

    one = sub.add_parser("doc")
    one.add_argument("id", help="dodis id e.g. 1997-3458 or doc/…")
    one.set_defaults(func=doc)

    args = parser.parse_args()
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("dodis", profile="dodis") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
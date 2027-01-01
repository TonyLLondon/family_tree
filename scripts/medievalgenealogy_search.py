#!/usr/bin/env python3
"""medievalgenealogy.org.uk — medieval English genealogy (Chris Phillips).

The site's FreeFind index does not answer usefully to plain ``curl``; use
browser-fleet (profile ``medievalgenealogy``), **10 s** apart. Named searches and
single-page reads only.

    .venv/bin/python scripts/medievalgenealogy_search.py search Braithwaite
    .venv/bin/python scripts/medievalgenealogy_search.py page fines/abstracts/CP_25_1_278_143.shtml

Policy: policies/automated-source-access.md.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0

HOST = "www.medievalgenealogy.org.uk"
BASE = f"https://{HOST}"
SEARCH = f"{BASE}/search.shtml"
WAIT_RESULTS_SEC = 25

JS_GUARD = """() => {
  const t = (document.body && document.body.innerText) || '';
  if (/^\\s*406\\s*Not Acceptable/i.test(document.title) || /^406\\s*Not Acceptable/i.test(t.slice(0, 200))) {
    return 'REFUSAL: block page (406).';
  }
  if (/Too Many|Access denied/i.test(t)) return 'REFUSAL: ' + t.slice(0, 300);
  return '';
}"""

JS_SUBMIT_SEARCH = """(query) => {
  const inp = document.querySelector('form[action*="freefind"] input[name=query]')
    || document.querySelector('input[name=query]');
  if (!inp || !inp.form) return 'no search form';
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(inp, query);
  inp.dispatchEvent(new Event('input', {bubbles: true}));
  inp.form.submit();
  return 'submitted';
}"""

JS_READ_RESULTS = """() => {
  const g = (() => {
    const t = document.body.innerText || '';
    if (/^\\s*406\\s*Not Acceptable/i.test(document.title)) return 'REFUSAL: 406';
    return '';
  })();
  if (g) return g;
  const t = document.body.innerText;
  const m = t.match(/Found (\\d+) items?/i);
  if (/No pages were found/i.test(t)) return '0 results\\nURL: ' + location.href;
  let out = m ? m[0] : 'Results page (still loading or empty)';
  const links = [...document.querySelectorAll('a[href*="medievalgenealogy.org.uk"], a[href*="freefind.com"]')]
    .map(a => {
      const row = a.closest('tr, li, p, div');
      const ctx = (row && row.innerText || a.innerText || '').replace(/\\s+/g, ' ').trim();
      return ctx.slice(0, 220) + '\\n  ' + a.href;
    });
  const seen = new Set();
  const lines = [];
  for (const line of links) {
    const href = line.split('\\n').pop().trim();
    if (seen.has(href)) continue;
    seen.add(href);
    if (/freefind|search\\.shtml/i.test(href)) continue;
    lines.push(line);
    if (lines.length >= 20) break;
  }
  if (lines.length) out += '\\n\\n' + lines.join('\\n\\n');
  else {
    const i = t.search(/Found \\d+ items?/i);
    if (i >= 0) out += '\\n' + t.slice(i, i + 2200);
  }
  return out + '\\nURL: ' + location.href;
}"""

JS_READ_PAGE = """() => {
  const g = (() => {
    const t = document.body.innerText || '';
    if (/^\\s*406\\s*Not Acceptable/i.test(document.title)) return 'REFUSAL: 406';
    if (/page not found|pagenotfound/i.test(t + location.href)) return 'MISS: page not found';
    return '';
  })();
  if (g) return g;
  let text = document.body.innerText.replace(/\\n\\s*\\n+/g, '\\n');
  if (text.length > 20000) text = text.slice(0, 20000) + '\\n… [truncated]';
  return document.title + '\\n\\n' + text + '\\nURL: ' + location.href;
}"""


def fail(msg: str, code: int = 1) -> None:
    print(msg, file=sys.stderr)
    sys.exit(code)


def page_url(path: str) -> str:
    path = path.strip()
    if path.startswith("http"):
        return path
    return BASE + ("/" if not path.startswith("/") else "") + path.lstrip("/")


def cmd_search(args: argparse.Namespace) -> None:
    if not args.query.strip():
        fail("Search query required.")
    with Browser("medievalgenealogy", profile="medievalgenealogy") as browser:
        browser.navigate(SEARCH, settle=False)
        time.sleep(3)
        msg = browser.evaluate(f"() => ({JS_SUBMIT_SEARCH})({json.dumps(args.query.strip())})")
        if msg != "submitted":
            fail(msg)
        time.sleep(8)
        text = ""
        for _ in range(WAIT_RESULTS_SEC):
            time.sleep(1)
            text = browser.evaluate(JS_READ_RESULTS)
            if text.startswith("REFUSAL:"):
                fail(text)
            href = browser.evaluate("() => location.href")
            if (
                re.search(r"Found \d+ items?", text)
                or "0 results" in text
                or "No pages were found" in text
            ) and ("freefind.com" in href or "medievalgenealogy.org.uk" in href):
                break
        if not text:
            fail("Empty search results.")
        print(text)


def cmd_page(args: argparse.Namespace) -> None:
    url = page_url(args.path)
    with Browser("medievalgenealogy", profile="medievalgenealogy") as browser:
        browser.navigate(url, settle=False)
        time.sleep(3)
        guard = browser.evaluate(JS_GUARD)
        if guard.startswith("REFUSAL:"):
            fail(guard)
        text = browser.evaluate(JS_READ_PAGE)
        if text.startswith("REFUSAL:") or text.startswith("MISS:"):
            fail(text)
        print(text)


def cmd_check(_args: argparse.Namespace) -> None:
    fleet_browser.PAUSE = 0
    with Browser("medievalgenealogy", profile="medievalgenealogy") as browser:
        browser.navigate(BASE, settle=False)
        time.sleep(3)
        title = browser.evaluate("() => document.title")
        has_form = browser.evaluate(
            "() => !!document.querySelector('form[action*=\"freefind\"]')"
        )
        print(json.dumps({"title": title, "freefind_form": has_form}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    chk = sub.add_parser("check", help="Home + search form diagnostic")
    chk.set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="FreeFind site search (one query per run)")
    sea.add_argument("query")
    sea.set_defaults(func=cmd_search)

    pg = sub.add_parser("page", help="Read one on-site .shtml / .htm page")
    pg.add_argument("path", help="Repo-style path under the site host")
    pg.set_defaults(func=cmd_page)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""Foundation for Medieval Genealogy — Medieval Lands (fmg.ac).

Charles Cawley's *Medieval Lands* prosopographies live under ``/Projects/MedLands/``.
Plain HTTP often answers **406 Not Acceptable** (LiteSpeed / ModSecurity); read pages
through browser-fleet (profile ``fmg``), **10 s** apart.

    .venv/bin/python scripts/fmg_search.py check
    .venv/bin/python scripts/fmg_search.py contents
    .venv/bin/python scripts/fmg_search.py chapter "ENGLAND, Kings 1066-1603.htm"
    .venv/bin/python scripts/fmg_search.py find "ENGLAND, Kings 1066-1603.htm" Neville

Use only for named ancestor lookups — short excerpts in vault notes, not wholesale
copying. Policy: policies/automated-source-access.md.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from urllib.parse import quote

import fleet_browser
import fleet_challenges
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0

BASE = "https://fmg.ac/Projects/MedLands"
CONTENTS = f"{BASE}/CONTENTS.htm"
INDEX = f"{BASE}/index.htm"

JS_GUARD = """() => {
  const t = (document.body && document.body.innerText) || '';
  if (/^\\s*406\\s*Not Acceptable/i.test(document.title) || /^406\\s*Not Acceptable/i.test(t.slice(0, 200))) {
    return 'REFUSAL: HTTP 406 / ModSecurity block.';
  }
  if (/Just a moment|SECURITY CHECK|you have been blocked|Access denied/i.test(t)) {
    return 'REFUSAL: ' + t.slice(0, 400);
  }
  if (/404 Article not found|can't be found/i.test(t)) {
    return 'MISS: ' + t.slice(0, 280);
  }
  return '';
}"""

JS_LIST_CHAPTERS = r"""() => {
  const guard = (() => {
    const t = document.body.innerText || '';
    if (/^\\s*406\\s*Not Acceptable/i.test(document.title)) return 'REFUSAL: 406';
    return '';
  })();
  if (guard) return guard;
  const links = [...document.querySelectorAll('a[href*=".htm"]')]
    .map(a => ({ text: a.textContent.replace(/\s+/g, ' ').trim(), href: a.href }))
    .filter(x => x.text && /MedLands/i.test(x.href));
  const seen = new Set();
  const lines = [];
  for (const x of links) {
    const key = x.href.split('/').pop();
    if (seen.has(key)) continue;
    seen.add(key);
    lines.push(x.text + ' | ' + x.href);
    if (lines.length >= 80) break;
  }
  return lines.join('\n') + '\nURL: ' + location.href;
}"""

JS_READ_CHAPTER = """() => {
  const g = (() => {
    const t = document.body.innerText || '';
    if (/^\\s*406\\s*Not Acceptable/i.test(document.title)) return 'REFUSAL: 406';
    if (/404 Article not found/i.test(t)) return 'MISS: chapter not found';
    return '';
  })();
  if (g) return g;
  let text = document.body.innerText.replace(/\\f/g, '').replace(/\\n\\s*\\n+/g, '\\n');
  if (text.length > 24000) text = text.slice(0, 24000) + '\\n… [truncated]';
  return document.title + '\\n\\n' + text + '\\nURL: ' + location.href;
}"""

JS_FIND = """(needle) => {
  const g = (() => {
    const t = document.body.innerText || '';
    if (/^\\s*406\\s*Not Acceptable/i.test(document.title)) return 'REFUSAL: 406';
    if (/404 Article not found/i.test(t)) return 'MISS: chapter not found';
    return '';
  })();
  if (g) return g;
  const n = (needle || '').toLowerCase();
  if (!n) return 'need a search term';
  const text = document.body.innerText;
  const lines = text.split(/\\r?\\n/);
  const hits = [];
  for (let i = 0; i < lines.length; i++) {
    if (!lines[i].toLowerCase().includes(n)) continue;
    const block = lines.slice(Math.max(0, i - 1), Math.min(lines.length, i + 4))
      .join('\\n').trim();
    hits.push(block);
    if (hits.length >= 15) break;
  }
  if (!hits.length) return 'No matches for ' + needle + ' on this page.\\nURL: ' + location.href;
  return hits.join('\\n---\\n') + '\\nURL: ' + location.href;
}"""


def fail(msg: str, code: int = 1) -> None:
    print(msg, file=sys.stderr)
    sys.exit(code)


def chapter_url(name: str) -> str:
    raw = name.strip()
    if raw.startswith("http"):
        return raw
    file = raw if raw.lower().endswith(".htm") else f"{raw}.htm"
    return f"{BASE}/{quote(file, safe='/%')}"


def read_after_navigate(browser: Browser, js: str) -> str:
    refuse = browser.evaluate(JS_GUARD)
    if refuse.startswith("REFUSAL:"):
        fail(refuse)
    if refuse.startswith("MISS:"):
        fail(refuse)
    text = browser.evaluate(js)
    if text.startswith("REFUSAL:") or text.startswith("MISS:"):
        fail(text)
    return text


def cmd_check(_args: argparse.Namespace) -> None:
    fleet_browser.PAUSE = 0
    with Browser("fmg", profile="fmg") as browser:
        browser.resize(1280, 900)
        browser.navigate(INDEX, settle=False)
        time.sleep(4)
        state = browser.evaluate(fleet_challenges.JS_PAGE_STATE) or {}
        print(
            json.dumps(
                {
                    "title": state.get("title"),
                    "href": state.get("href"),
                    "http_406": "406" in (state.get("title") or ""),
                    "medlands_index_ok": "Medieval Lands" in (state.get("title") or ""),
                },
                indent=2,
            )
        )


def cmd_contents(_args: argparse.Namespace) -> None:
    with Browser("fmg", profile="fmg") as browser:
        browser.navigate(CONTENTS, settle=False)
        time.sleep(4)
        print(read_after_navigate(browser, JS_LIST_CHAPTERS))


def cmd_chapter(args: argparse.Namespace) -> None:
    url = chapter_url(args.name)
    with Browser("fmg", profile="fmg") as browser:
        browser.navigate(url, settle=False)
        time.sleep(4)
        print(read_after_navigate(browser, JS_READ_CHAPTER))


def cmd_find(args: argparse.Namespace) -> None:
    url = chapter_url(args.name)
    with Browser("fmg", profile="fmg") as browser:
        browser.navigate(url, settle=False)
        time.sleep(4)
        refuse = browser.evaluate(JS_GUARD)
        if refuse.startswith("REFUSAL:") or refuse.startswith("MISS:"):
            fail(refuse)
        out = browser.evaluate(f"() => ({JS_FIND})({json.dumps(args.term)})")
        if out.startswith("REFUSAL:") or out.startswith("MISS:"):
            fail(out)
        print(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    chk = sub.add_parser("check", help="MedLands reachability on profile fmg")
    chk.set_defaults(func=cmd_check)

    con = sub.add_parser("contents", help="Chapter links from CONTENTS.htm")
    con.set_defaults(func=cmd_contents)

    ch = sub.add_parser("chapter", help="Read one MedLands .htm chapter (excerpt)")
    ch.add_argument("name", help="File name or URL, e.g. 'ENGLAND, Kings 1066-1603.htm'")
    ch.set_defaults(func=cmd_chapter)

    fd = sub.add_parser("find", help="Search within one chapter (case-insensitive)")
    fd.add_argument("name", help="Chapter file name or URL")
    fd.add_argument("term", help="Surname or phrase to locate")
    fd.set_defaults(func=cmd_find)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
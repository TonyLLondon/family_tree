#!/usr/bin/env python3
"""Hungaricana (library.hungaricana.hu) — search and document viewer.

Plain HTTP often answers **403**; browser-fleet profile ``hungaricana`` reaches
search and viewers. Search uses a base64 ``list`` query on ``/search/results/``.

    .venv/bin/python scripts/hungaricana_search.py check
    .venv/bin/python scripts/hungaricana_search.py search Addobbati
    .venv/bin/python scripts/hungaricana_search.py search "Schematismus Landwehr" --lang hu
    .venv/bin/python scripts/hungaricana_search.py view MilitarAlmanachSchematismus_1887 --pg 471
    .venv/bin/python scripts/hungaricana_search.py view Landwehr_1894 --query Addobbati --pg 376

Policy: policies/automated-source-access.md. Named lookups only; one command per run.
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
import time
import urllib.parse

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
HOST = "library.hungaricana.hu"
BASE = f"https://{HOST}"

JS_SEARCH = r"""() => {
  const guard = (() => {
    const title = document.title || '';
    const t = (document.body && document.body.innerText) || '';
    if (/403 forbidden|http 403|access denied|error 403/i.test(title + '\n' + t.slice(0, 800))) return 'REFUSAL';
    return '';
  })();
  if (guard) return guard;
  const m = document.body.innerText.match(/Hits?\s*\([^)]+\)|Találatok\s*\([^)]+\)/i);
  const header = m ? m[0] : 'Results';
  const lines = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a[href*="/view/"]')) {
    let h = (a.href || '').split('?')[0];
    if (!/\/view\/[^/]+\/?$/.test(h)) continue;
    if (!h.endsWith('/')) h += '/';
    if (seen.has(h)) continue;
    const title = (a.innerText || '').replace(/\s+/g, ' ').trim();
    if (title.length < 4) continue;
    seen.add(h);
    lines.push(title.slice(0, 120) + ' | ' + h);
    if (lines.length >= 25) break;
  }
  return header + '\n\n' + (lines.length ? lines.join('\n') : '(no /view/ hits parsed)') + '\nURL: ' + location.href;
}"""

JS_VIEW = r"""() => {
  const t = (document.body && document.body.innerText) || '';
  if (/403 forbidden|http 403|access denied|error 403/i.test((document.title||'') + '\n' + t.slice(0, 800))) {
    return 'REFUSAL:' + t.slice(0, 300);
  }
  const title = document.title || '';
  const snippet = t.replace(/\s+/g, ' ').trim().slice(0, 5500);
  return title + '\n\n' + snippet + '\nURL: ' + location.href;
}"""


def list_token(query: str) -> str:
    raw = json.dumps({"query": query.strip()}, ensure_ascii=False).encode()
    return base64.b64encode(raw).decode()


def results_url(query: str, *, lang: str = "en") -> str:
    token = urllib.parse.quote(list_token(query), safe="")
    return f"{BASE}/{lang}/search/results/?list={token}"


def view_url(
    collection: str,
    *,
    lang: str = "en",
    pg: int | None = None,
    query: str = "",
) -> str:
    cid = collection.strip().strip("/")
    url = f"{BASE}/{lang}/view/{cid}/"
    params: dict[str, str] = {}
    if query.strip():
        params["query"] = query.strip()
    if pg is not None:
        params["pg"] = str(max(1, pg))
    if params:
        url += "?" + urllib.parse.urlencode(params)
    return url


def navigate_read(browser: Browser, url: str, js: str) -> str:
    browser.resize(1440, 900)
    browser.navigate(
        url,
        settle=True,
        settle_timeout_sec=120,
        anticf_host=HOST,
        raise_on_settle_fail=False,
    )
    for _ in range(25):
        time.sleep(1)
        title = browser.evaluate("() => document.title || ''") or ""
        text = browser.evaluate(js)
        if text == "REFUSAL":
            if "Hungaricana" in title or "Könyvtár" in title:
                continue
            sys.exit("REFUSAL: Hungaricana 403 in browser — stop and report.")
        if text.startswith("REFUSAL:"):
            if "Hungaricana" in title or "Könyvtár" in title:
                continue
            sys.exit(text)
        ready = (
            "Hungaricana" in title
            or "Könyvtár" in title
            or "Hits" in text
            or "Találatok" in text
            or " | Library | " in text
        )
        if ready and len(text) > 50:
            return text
    sys.exit("Empty or slow Hungaricana page — stop and report.")


def cmd_check(_args: argparse.Namespace) -> None:
    with Browser("hungaricana", profile="hungaricana") as browser:
        url = view_url("MilitarAlmanachSchematismus_1887", pg=471)
        text = navigate_read(browser, url, JS_VIEW)
        ok = "Militär" in text or "Schematismus" in text or "1887" in text
        print(
            {
                "ok": ok,
                "profile": "hungaricana",
                "note": "Use search/view subcommands; plain curl often 403.",
            }
        )


def cmd_search(args: argparse.Namespace) -> None:
    if not args.query.strip():
        sys.exit("Need a search query.")
    lang = (args.lang or "en").strip().lower()
    url = results_url(args.query, lang=lang)
    with Browser("hungaricana", profile="hungaricana") as browser:
        print(navigate_read(browser, url, JS_SEARCH))


def cmd_view(args: argparse.Namespace) -> None:
    if not args.collection.strip():
        sys.exit("Need a collection id (e.g. MilitarAlmanachSchematismus_1887).")
    lang = (args.lang or "en").strip().lower()
    url = view_url(
        args.collection,
        lang=lang,
        pg=args.pg,
        query=args.query or "",
    )
    with Browser("hungaricana", profile="hungaricana") as browser:
        print(navigate_read(browser, url, JS_VIEW))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check").set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="Full-text hit list (one page per run)")
    sea.add_argument("query")
    sea.add_argument("--lang", default="en", choices=("en", "hu"))
    sea.set_defaults(func=cmd_search)

    view = sub.add_parser("view", help="Open a digitised volume by collection id")
    view.add_argument("collection", help="e.g. Landwehr_1894 or MilitarAlmanachSchematismus_1887")
    view.add_argument("--pg", type=int, default=None, help="Page number in viewer")
    view.add_argument("--query", default="", help="Highlight search string on page")
    view.add_argument("--lang", default="en", choices=("en", "hu"))
    view.set_defaults(func=cmd_view)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
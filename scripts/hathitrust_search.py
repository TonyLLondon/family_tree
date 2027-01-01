#!/usr/bin/env python3
"""HathiTrust catalogue — Bibliographic API (curl) + catalog UI (browser).

Keyword search exists only on the **Firebird** catalog UI
(``catalog.hathitrust.org``), which is behind Cloudflare **managed** challenge on
plain HTTP. The **Bibliographic API** (by ISBN, LCCN, OCLC, record number, …) and
**OAI** ``oai.hathitrust.org`` work without a browser; they are not keyword search.

    .venv/bin/python scripts/hathitrust_search.py check
    .venv/bin/python scripts/hathitrust_search.py search Saginian
    .venv/bin/python scripts/hathitrust_search.py volumes recordnumber 000123456

Policy: policies/automated-source-access.md, policies/browser-checks.md.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
UA = "Mozilla/5.0 (compatible; family-tree-research/1.0)"
CATALOG = "https://catalog.hathitrust.org"
API = f"{CATALOG}/api/volumes/brief"
OAI = "https://oai.hathitrust.org/"
HOST = "catalog.hathitrust.org"

VERIFY_MARKERS = (
    "Just a moment",
    "Performing security verification",
    "security service to protect",
)

JS_RESULTS = r"""() => {
  const t = document.body?.innerText || '';
  if (/Just a moment|Performing security verification/i.test(t)) return 'BROWSER_CHECK';
  const rows = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a[href*="/Record/"]')) {
    const h = a.href || '';
    if (seen.has(h)) continue;
    const label = (a.innerText || '').replace(/\s+/g, ' ').trim();
    if (label.length < 3) continue;
    seen.add(h);
    rows.push(h + '\t' + label.slice(0, 120));
    if (rows.length >= 25) break;
  }
  const summary = (t.match(/(\d+)\s+results?/i) || [])[0] || t.slice(0, 120);
  if (!rows.length) {
    return summary + '\n\n(no /Record/ links yet)\nURL: ' + location.href + '\n\n' + t.slice(0, 3500);
  }
  return summary + '\n\n' + rows.join('\n') + '\nURL: ' + location.href;
}"""


def pace() -> None:
    time.sleep(fleet_browser.PAUSE)


def http_status(url: str) -> int:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def retry_after_browser_check(browser: Browser, url: str) -> None:
    from fleet_challenges import CHALLENGE_MARKERS, settle_page

    markers = VERIFY_MARKERS + CHALLENGE_MARKERS
    for _ in range(3):
        blob = browser.evaluate(
            "() => (document.title || '') + '\\n' + ((document.body && document.body.innerText) || '').slice(0, 900)"
        )
        if not any(m in (blob or "") for m in markers):
            return
        browser.focus()
        settle_page(browser.lease, timeout_sec=120, anticf_host=HOST, focus=True)
        browser.navigate(
            url,
            settle=True,
            settle_timeout_sec=120,
            anticf_host=HOST,
            raise_on_settle_fail=False,
        )
        time.sleep(3)
    sys.exit("Refused: catalog.hathitrust.org Cloudflare check not cleared — stop and report.")


def catalog_search_url(query: str) -> str:
    return (
        f"{CATALOG}/Search/Home?"
        + urllib.parse.urlencode({"lookfor": query, "type": "all"})
    )


def cmd_check(_args: argparse.Namespace) -> None:
    home = f"{CATALOG}/Search/Home?lookfor=test&type=all"
    api = f"{API}/isbn/9780520034567.json"
    print(f"catalog UI (curl): HTTP {http_status(home)}")
    pace()
    print(f"Bibliographic API (curl): HTTP {http_status(api)}")
    pace()
    print(f"OAI Identify (curl): HTTP {http_status(OAI + '?verb=Identify')}")


def cmd_search(args: argparse.Namespace) -> None:
    url = catalog_search_url(args.query)
    with Browser("ht-search", profile="hathitrust") as browser:
        browser.resize(1440, 900)
        browser.focus()
        browser.navigate(
            url,
            settle=True,
            settle_timeout_sec=120,
            anticf_host=HOST,
            raise_on_settle_fail=False,
        )
        retry_after_browser_check(browser, url)
        for _ in range(24):
            time.sleep(3)
            blob = browser.evaluate(JS_RESULTS)
            if blob == "BROWSER_CHECK":
                retry_after_browser_check(browser, url)
                continue
            if not blob:
                continue
            if re.search(r"\d+\s+results?", blob, re.I) or "/Record/" in blob:
                print(blob)
                return
            if len(blob) > 200 and "Firebird" not in blob and "no /Record/ links yet" not in blob:
                print(blob)
                return
        blob = browser.evaluate(JS_RESULTS) or ""
        if blob and blob != "BROWSER_CHECK":
            print(blob)
            return
        sys.exit("Refused: HathiTrust catalog empty or blocked after wait — stop and report.")


def cmd_volumes(args: argparse.Namespace) -> None:
    id_type = args.id_type.strip().lower()
    value = urllib.parse.quote(args.value.strip(), safe="")
    url = f"{API}/{id_type}/{value}.json"
    pace()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode())
    print(json.dumps(data, indent=2, ensure_ascii=False)[:12000])


def main() -> None:
    parser = argparse.ArgumentParser(description="HathiTrust catalogue search and Bibliographic API.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    chk = sub.add_parser("check", help="curl status: catalog UI vs API vs OAI")
    chk.set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="Keyword search via browser (profile hathitrust)")
    sea.add_argument("query")
    sea.set_defaults(func=cmd_search)

    vol = sub.add_parser("volumes", help="Bibliographic API lookup by identifier (plain HTTP)")
    vol.add_argument(
        "id_type",
        choices=("oclc", "lccn", "issn", "isbn", "htid", "recordnumber"),
    )
    vol.add_argument("value")
    vol.set_defaults(func=cmd_volumes)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""Le Temps archives (letempsarchives.ch) — search via vault browser.

    scripts/letemps_search.py search "Stump"
    scripts/letemps_search.py harvest ARTICLE_URL -o page.png

See policies/automated-source-access.md § Le Temps archives.
"""
from __future__ import annotations

import argparse
import base64
import re
import urllib.parse

import fleet_browser

BASE = "https://www.letempsarchives.ch"

JS_RESULTS = """() => {
  const rows = [];
  for (const a of document.querySelectorAll('a[href]')) {
    const label = a.innerText.replace(/\\s+/g, ' ').trim();
    if (!label || label.length < 4) continue;
    if (/—\\s*page|page\\s*\\d|JDG|GDL|GT|LT/i.test(label)) {
      rows.push(a.href + '\\t' + label.slice(0, 120));
    }
  }
  if (rows.length) return [...new Set(rows)].slice(0, 25).join('\\n');
  return document.body.innerText.replace(/\\s+/g, ' ').trim().slice(0, 3500);
}"""


_JS_ISSUE_PAGE = re.compile(
    r"/page/(?P<issue>[A-Z0-9_]+)/(?P<page>\d+)/article/(?P<article_id>\d+)/",
    re.I,
)

JS_IIIF_DOWNLOAD = """async (url) => {
  const r = await fetch(url, {credentials: 'include'});
  if (!r.ok) return {error: r.status + ' ' + r.statusText};
  const buf = await r.arrayBuffer();
  let bin = '';
  const bytes = new Uint8Array(buf);
  for (let i = 0; i < bytes.length; i += 0x8000) {
    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  }
  return {data: btoa(bin), bytes: bytes.length};
}"""


def iiif_url(issue: str, page: int, width: int = 1400) -> str:
    return f"{BASE}/iiif/{issue}_{page}/full/{width},/0/default.jpg"


def harvest(args, browser: fleet_browser.Browser) -> None:
    m = _JS_ISSUE_PAGE.search(args.url)
    if not m:
        raise SystemExit("URL must match .../page/<ISSUE>/<page>/article/<id>/...")
    issue = m.group("issue")
    page = int(m.group("page"))
    url = iiif_url(issue, page, args.width)
    browser.navigate(args.url)
    browser.wait(3)
    value = browser.evaluate(f"async () => ({JS_IIIF_DOWNLOAD})({url!r})")
    if value.get("error"):
        raise SystemExit(f"IIIF fetch failed: {value['error']}")
    data = base64.b64decode(value["data"])
    open(args.output, "wb").write(data)
    print(args.output, f"({len(data)} bytes)", url)


def search(args, browser: fleet_browser.Browser) -> None:
    if args.adv:
        path = "/advSearch"
        params: dict[str, str] = {}
    else:
        path = "/recherche"
        params = {"q": args.query}
    url = f"{BASE}{path}?{urllib.parse.urlencode(params)}" if params else f"{BASE}{path}"
    print(browser.read(url, JS_RESULTS, tries=12))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.add_argument("--adv", action="store_true", help="Open advanced search (no auto-query)")
    sea.set_defaults(func=search)

    har = sub.add_parser("harvest", help="Save IIIF page JPEG for an article URL")
    har.add_argument("url")
    har.add_argument("-o", "--output", required=True)
    har.add_argument("--width", type=int, default=1400)
    har.set_defaults(func=harvest)

    args = parser.parse_args()
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("letemps", profile="letemps") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
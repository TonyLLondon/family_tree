#!/usr/bin/env python3
"""State Archive in Zadar (dazd.hr) — register inventories and volume pages.

    scripts/dazd_search.py registers --mjesto zadar [--filter Sime]
    scripts/dazd_search.py pregled https://www.dazd.hr/en/pregled/invbr1529/...
    scripts/dazd_search.py fond dazd-0378
    scripts/dazd_search.py page https://www.dazd.hr/en/pregled/invbr1797/... 100 -o page.jpg

HTTP where the portal serves HTML; browser-fleet for pregled viewer metadata.
See policies/automated-source-access.md § DAZD.
"""
from __future__ import annotations

import argparse
import html
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

import fleet_browser

BASE = "https://www.dazd.hr"
VODIC = "https://vodic.dazd.hr"
STAMP = os.path.expanduser("~/.cache/family_tree/dazd_last_request")
PAUSE = 10.0
UA = "family_tree/dazd_search (+vault research)"


def pace_http() -> None:
    try:
        wait = PAUSE - (time.time() - os.path.getmtime(STAMP))
    except OSError:
        wait = 0
    if wait > 0:
        time.sleep(wait)
    os.makedirs(os.path.dirname(STAMP), exist_ok=True)
    open(STAMP, "w").close()


def http_get(url: str) -> str:
    pace_http()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"HTTP {exc.code} for {url}") from exc


def strip_tags(fragment: str) -> str:
    text = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def cmd_registers(args: argparse.Namespace) -> None:
    url = f"{BASE}/en/books/register-books?mjesto={urllib.parse.quote(args.mjesto)}"
    body = http_get(url)
    rows = []
    for m in re.finditer(
        r'<th[^>]*scope="row"[^>]*>(.*?)</th>.*?href="([^"]+pregled[^"]*)"',
        body,
        re.S | re.I,
    ):
        label = strip_tags(m.group(1))
        href = html.unescape(m.group(2))
        if args.filter and args.filter.lower() not in label.lower():
            continue
        rows.append(f"{label}\t{href}")
    if not rows:
        for row in re.finditer(r"<tr[^>]*>(.*?)</tr>", body, re.S | re.I):
            text = strip_tags(row.group(1))
            if len(text) < 15:
                continue
            if args.filter and args.filter.lower() not in text.lower():
                continue
            rows.append(text[:240])
    print(f"{len(rows)} table rows\n")
    for line in rows[: args.limit]:
        print(line)


def cmd_fond(args: argparse.Namespace) -> None:
    slug = args.fond_id.strip("/")
    if re.fullmatch(r"\d+", slug):
        slug = f"dazd-{slug}"
    url = f"{VODIC}/{slug}/"
    body = http_get(url)
    title = strip_tags(re.search(r"<title>(.*?)</title>", body, re.S).group(1)) if "<title>" in body else slug
    print(title)
    body = re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", body, flags=re.S | re.I)
    main = re.search(r"<main[^>]*>(.*?)</main>|<article[^>]*>(.*?)</article>", body, re.S)
    text = strip_tags((main.group(1) or main.group(2)) if main else body)
    print(text)


def cmd_page(args: argparse.Namespace) -> None:
    """Save one page image of a digitised volume. The volume's page list is cached."""
    url = args.url if args.url.startswith("http") else BASE + args.url
    cache = os.path.expanduser(f"~/.cache/family_tree/dazd/{url.rstrip('/').split('/')[-1]}.html")
    if os.path.exists(cache):
        body = open(cache, encoding="utf-8").read()
    else:
        body = http_get(url)
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        with open(cache, "w", encoding="utf-8") as fh:
            fh.write(body)
    found = re.findall(r"""["'](https?://[^"'<>]*/archives/[^"'<>]*?\.jpe?g)""", body, re.I)
    pages = list(dict.fromkeys(html.unescape(u) for u in found))
    if not 1 <= args.number <= len(pages):
        raise SystemExit(f"{len(pages)} pages in this volume; no page {args.number}")
    target = pages[args.number - 1]
    pace_http()
    req = urllib.request.Request(urllib.parse.quote(target, safe=":/,%"), headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = resp.read()
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"HTTP {exc.code} for {target}") from exc
    if not data.startswith(b"\xff\xd8"):
        raise SystemExit(f"Not an image: {target}")
    with open(args.output, "wb") as fh:
        fh.write(data)
    print(f"page {args.number} of {len(pages)}: {target.split('/')[-1]} -> {args.output} ({len(data)} bytes)")


JS_PREGLED = """() => {
  const t = document.body.innerText.replace(/\\s+/g, ' ').trim();
  const imgs = [...document.querySelectorAll('img[src*="DSC"], a[href*="DSC"]')]
    .slice(0, 12).map(e => (e.src || e.href || '').split('/').pop());
  return (imgs.length ? 'images: ' + imgs.join(', ') + '\\n\\n' : '') + t.slice(0, 3500);
}"""


def cmd_pregled(args, browser: fleet_browser.Browser) -> None:
    url = args.url if args.url.startswith("http") else BASE + args.url
    print(browser.read(url, JS_PREGLED, tries=12))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    reg = sub.add_parser("registers", help="Scrape register-books inventory table")
    reg.add_argument("--mjesto", default="zadar")
    reg.add_argument("--filter", help="Substring filter on row text")
    reg.add_argument("--limit", type=int, default=40)
    reg.set_defaults(func=lambda a: cmd_registers(a))

    fond = sub.add_parser("fond", help="Vodič fond inventory page")
    fond.add_argument("fond_id", help="e.g. 0378, dazd-0378, or a page name such as 0577-biljeznici-zadra-1768-1847")
    fond.set_defaults(func=lambda a: cmd_fond(a))

    pre = sub.add_parser("pregled", help="Open digitised volume viewer (browser)")
    pre.add_argument("url")
    pre.set_defaults(func=cmd_pregled)

    page = sub.add_parser("page", help="Save one page image of a digitised volume")
    page.add_argument("url")
    page.add_argument("number", type=int, help="1-based position in the volume viewer")
    page.add_argument("-o", "--output", required=True)
    page.set_defaults(func=lambda a: cmd_page(a))

    args = parser.parse_args()
    if args.command == "pregled":
        fleet_browser.PAUSE = 10
        with fleet_browser.Browser("dazd", profile="dazd") as browser:
            args.func(args, browser)
    else:
        args.func(args)


if __name__ == "__main__":
    main()
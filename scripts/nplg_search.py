#!/usr/bin/env python3
"""National Parliamentary Library of Georgia — Iverieli DSpace (dspace.nplg.gov.ge).

``robots.txt`` disallows ``/simple-search`` and ``/discover``. Bare ``/simple-search``
returns HTTP **410 Gone**; named searches use ``envfv`` from the site homepage
``<meta name="sourcefv" …>``. User approved this **31 December 2026** (Georgian /
Saginashvili research). Stop on 410/403/429, login, or CAPTCHA — do not probe
alternate routes if ``envfv`` stops working.

    .venv/bin/python scripts/nplg_search.py check
    .venv/bin/python scripts/nplg_search.py search საგინაშვილი
    .venv/bin/python scripts/nplg_search.py search "ალექსანდრე ბატონიშვილი" --start 0
    .venv/bin/python scripts/nplg_search.py item 1234/319755
    .venv/bin/python scripts/nplg_search.py download /bitstream/1234/319755/1212682/The_Messenger_2020_N74.pdf -o out.pdf

Policy: policies/automated-source-access.md.
"""
from __future__ import annotations

import argparse
import html
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://dspace.nplg.gov.ge"
UA = "Mozilla/5.0 (compatible; family-tree-research/1.0)"
PAUSE = 10.0
STAMP = Path.home() / ".cache/family_tree/nplg_last_request"

RE_SOURCEFV = re.compile(
    r'<meta[^>]+name=["\']sourcefv["\'][^>]+content=["\']([^"\']+)["\']',
    re.I,
)
RE_RESULTS = re.compile(
    r"Results\s+(\d+)-(\d+)\s+of\s+(\d+)",
    re.I,
)
RE_HANDLE_ROW = re.compile(
    r'<td[^>]*headers="t3"[^>]*>\s*<a href="(/handle/[^"]+)">([^<]+)</a>',
    re.I | re.S,
)
RE_AUTHOR = re.compile(
    r'<td[^>]*headers="t4"[^>]*>\s*<em>([^<]+)</em>',
    re.I | re.S,
)
RE_BITSTREAM = re.compile(r'href="(/bitstream/[^"]+\.pdf[^"]*)"', re.I)


def pace() -> None:
    STAMP.parent.mkdir(parents=True, exist_ok=True)
    if STAMP.exists():
        time.sleep(max(0.0, PAUSE - (time.time() - STAMP.stat().st_mtime)))
    STAMP.touch()


def read_home_chunk() -> str:
    pace()
    req = urllib.request.Request(f"{BASE}/", headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return resp.read(65536).decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        if err.code in (403, 410, 429):
            sys.exit(f"Refused: HTTP {err.code} on NPLG home — stop and report.")
        sys.exit(f"HTTP {err.code} from NPLG — stop and report.")
    except urllib.error.URLError as err:
        sys.exit(f"Refused: {err.reason}")


def envfv_token() -> str:
    page = read_home_chunk()
    m = RE_SOURCEFV.search(page)
    if not m:
        sys.exit("Refused: sourcefv meta missing on NPLG home — stop and report.")
    return m.group(1).strip()


def fetch(url: str, *, binary: bool = False) -> bytes | str:
    pace()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = resp.read()
    except urllib.error.HTTPError as err:
        body = err.read(800).decode("utf-8", "replace")
        if err.code in (403, 410, 429) or "Gone" in body or "captcha" in body.lower():
            sys.exit(f"Refused: HTTP {err.code} from NPLG — stop and report.")
        if "Sign on" in body or "password-login" in body:
            sys.exit("Refused: NPLG login required — stop and report.")
        sys.exit(f"HTTP {err.code} from NPLG — stop and report.")
    except urllib.error.URLError as err:
        sys.exit(f"Refused: {err.reason}")
    if binary:
        return data
    text = data.decode("utf-8", "replace")
    if "captcha" in text.lower() and "discovery-result" not in text.lower():
        sys.exit("Refused: CAPTCHA on NPLG — stop and report.")
    return text


def search_url(query: str, *, envfv: str, start: int = 0, rpp: int = 10) -> str:
    params = {
        "query": query.strip(),
        "envfv": envfv,
        "sort_by": "score",
        "order": "desc",
        "rpp": str(rpp),
        "etal": "0",
        "start": str(max(0, start)),
    }
    return f"{BASE}/simple-search?" + urllib.parse.urlencode(params)


def parse_search(page: str) -> str:
    m = RE_RESULTS.search(page)
    header = m.group(0) if m else "Results (count not parsed)"
    lines = [header]
    rows = list(RE_HANDLE_ROW.finditer(page))
    for row in rows[:20]:
        path = html.unescape(row.group(1))
        title = html.unescape(re.sub(r"\s+", " ", row.group(2)))
        auth = ""
        after = page[row.end() : row.end() + 400]
        am = RE_AUTHOR.search(after)
        if am:
            auth = html.unescape(re.sub(r"\s+", " ", am.group(1)))
        lines.append(f"{title} | {auth} | {BASE}{path}")
    if len(lines) == 1:
        lines.append("(no handle rows parsed)")
    return "\n".join(lines)


def item_url(handle: str) -> str:
    h = handle.strip().lstrip("/")
    if not h.startswith("handle/"):
        h = "handle/" + h
    return f"{BASE}/{h}"


def cmd_check(_args: argparse.Namespace) -> None:
    token = envfv_token()
    page = fetch(search_url("test", envfv=token, start=0))
    ok = "discovery-result" in page or RE_RESULTS.search(page) is not None
    print({"ok": ok, "envfv": token, "search": "enabled"})


def cmd_search(args: argparse.Namespace) -> None:
    if not args.query.strip():
        sys.exit("Need a search query.")
    token = envfv_token()
    url = search_url(args.query, envfv=token, start=args.start or 0, rpp=args.rpp or 10)
    print(parse_search(fetch(url)))
    print(f"URL: {url}")


def cmd_item(args: argparse.Namespace) -> None:
    url = item_url(args.handle)
    page = fetch(url)
    text = re.sub(r"<[^>]+>", " ", page)
    text = html.unescape(re.sub(r"\s+", " ", text)).strip()
    pdfs = RE_BITSTREAM.findall(page)
    out = text[:5000]
    if pdfs:
        out += "\n\nBitstreams:\n" + "\n".join(
            (p if p.startswith("http") else BASE + p) for p in pdfs[:15]
        )
    print(out + f"\n\nURL: {url}")


def cmd_download(args: argparse.Namespace) -> None:
    path = args.path.strip()
    if path.startswith("http"):
        url = path
    elif path.startswith("/"):
        url = BASE + path
    else:
        url = f"{BASE}/{path.lstrip('/')}"
    data = fetch(url, binary=True)
    if not data.startswith(b"%PDF"):
        sys.exit("Not a PDF or refused — stop and report.")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"Wrote {len(data)} bytes to {out}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check").set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="simple-search (one page per run, named query)")
    sea.add_argument("query")
    sea.add_argument("--start", type=int, default=0, help="Pagination offset (0, 10, 20, …)")
    sea.add_argument("--rpp", type=int, default=10, help="Results per page")
    sea.set_defaults(func=cmd_search)

    itm = sub.add_parser("item", help="Item page by handle, e.g. 1234/319755")
    itm.add_argument("handle")
    itm.set_defaults(func=cmd_item)

    dl = sub.add_parser("download", help="Bitstream or PDF URL/path")
    dl.add_argument("path", help="/bitstream/… or full https URL")
    dl.add_argument("-o", "--output", required=True)
    dl.set_defaults(func=cmd_download)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
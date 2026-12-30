#!/usr/bin/env python3
"""IrishGenealogy.ie — civil and church record search (paced GET).

Civil record pages and register PDFs are plain HTTP. Church and civil search
results are server-rendered from GET /search with the same query params as the
site form (see sources/corpus/enright-catherine-1871-search-2026/reference.md).

    scripts/irish_genealogy.py search --church --event marriage --surname White \\
        --given Matthew --location Carlow --year-start 1825 --year-end 1837
    scripts/irish_genealogy.py view cima-2417615
    scripts/irish_genealogy.py pdf /files/civil/.../4340469.pdf -o death.pdf

One request per run, at least 10 seconds since the last request (any tool).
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

BASE = "https://www.irishgenealogy.ie"
STAMP = os.path.expanduser("~/.cache/family_tree/irish_genealogy_last_request")
PAUSE = 10.0
UA = "family_tree/irish_genealogy (+vault research; contact via irishgenealogy.ie)"


def pace() -> None:
    try:
        wait = PAUSE - (time.time() - os.path.getmtime(STAMP))
    except OSError:
        wait = 0
    if wait > 0:
        time.sleep(wait)
    os.makedirs(os.path.dirname(STAMP), exist_ok=True)
    open(STAMP, "w").close()


def get(url: str) -> str:
    pace()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read(800).decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code} for {url}: {body[:400]}") from exc


def download(url: str, dest: str) -> None:
    pace()
    path = url if url.startswith("http") else BASE + url
    req = urllib.request.Request(path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as resp, open(dest, "wb") as out:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            out.write(chunk)


def _strip_tags(fragment: str) -> str:
    text = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def parse_results(body: str) -> tuple[str, list[str]]:
    m = re.search(r'id="results"[^>]*>(.*?)</div>\s*<div id="pagination-wrapper"', body, re.S)
    if not m:
        return "", []
    block = m.group(1)
    if "No results found" in block:
        return "0", []
    count = re.search(r"(\d+)\s+results found", block)
    summary = count.group(1) if count else "?"
    rows = []
    for li in re.finditer(r"<li>\s*<a href=\"([^\"]+)\"[^>]*>(.*?)</a>\s*</li>", block, re.S):
        href, inner = li.group(1), li.group(2)
        title = _strip_tags(re.search(r"<h5[^>]*>(.*)</h5>", inner, re.S).group(1) if re.search(r"<h5", inner) else inner)
        rid = ""
        if "record_id=" in href:
            rid = urllib.parse.parse_qs(urllib.parse.urlparse(href).query).get("record_id", [""])[0]
        rows.append(f"{rid or href}\t{title}")
    return summary, rows


def build_search_params(args: argparse.Namespace) -> list[tuple[str, str]]:
    params: list[tuple[str, str]] = []
    if args.civil:
        params.append(("church-or-civil", "civil"))
    elif args.church:
        params.append(("church-or-civil", "church"))
    else:
        params.append(("church-or-civil", "all"))
    for name in ("birth", "death", "marriage", "baptism", "burial"):
        if getattr(args, name, False):
            params.append((f"event-{name}", "1"))
    if args.given:
        params.append(("firstname", args.given))
    if args.surname:
        params.append(("lastname", args.surname))
    if args.location:
        params.append(("location", args.location))
    if args.year_start is not None:
        params.append(("yearStart", str(args.year_start)))
    if args.year_end is not None:
        params.append(("yearEnd", str(args.year_end)))
    if args.exact:
        params.append(("exact-matches-only", "1"))
    if args.mother_surname:
        params.append(("mothers-surname", args.mother_surname))
    if args.spouse_given:
        params.append(("relation-0", "spouse"))
        params.append(("relation-first-0", args.spouse_given))
    if args.spouse_surname:
        if ("relation-0", "spouse") not in params:
            params.append(("relation-0", "spouse"))
        params.append(("relation-last-0", args.spouse_surname))
    if args.parent_given:
        params.append(("relation-0", "parent"))
        params.append(("relation-first-0", args.parent_given))
    if args.parent_surname:
        if ("relation-0", "parent") not in params:
            params.append(("relation-0", "parent"))
        params.append(("relation-last-0", args.parent_surname))
    if args.page > 1:
        params.append(("pg", str(args.page)))
    return params


def run_search(args: argparse.Namespace) -> None:
    if not any((args.birth, args.death, args.marriage, args.baptism, args.burial)):
        raise SystemExit("Choose at least one event: --birth, --death, --marriage, --baptism, --burial")
    q = urllib.parse.urlencode(build_search_params(args))
    url = f"{BASE}/search?{q}"
    body = get(url)
    total, rows = parse_results(body)
    print(f"URL: {url}")
    print(f"Results: {total}")
    for row in rows:
        print(row)


def run_view(args: argparse.Namespace) -> None:
    rid = args.record_id
    if rid.startswith("http"):
        url = rid
    else:
        url = f"{BASE}/view/?record_id={urllib.parse.quote(rid)}"
    body = get(url)
    for row in re.finditer(r"<tr><td>([^<:]+):</td>\s*<td>(.*?)</td></tr>", body, re.S):
        print(f"{_strip_tags(row.group(1))}: {_strip_tags(row.group(2))}")
    for link in re.finditer(r'href="(/files/[^"]+\.pdf)"', body):
        print(f"PDF: {BASE}{html.unescape(link.group(1))}")


def run_pdf(args: argparse.Namespace) -> None:
    path = args.path if args.path.startswith("/") else "/" + args.path.lstrip("/")
    download(path, args.output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sea = sub.add_parser("search", help="Run a record search (GET, server-rendered results)")
    scope = sea.add_mutually_exclusive_group()
    scope.add_argument("--civil", action="store_true")
    scope.add_argument("--church", action="store_true")
    sea.add_argument("--birth", action="store_true")
    sea.add_argument("--death", action="store_true")
    sea.add_argument("--marriage", action="store_true")
    sea.add_argument("--baptism", action="store_true")
    sea.add_argument("--burial", action="store_true")
    sea.add_argument("--given", help="First name")
    sea.add_argument("--surname", help="Last name")
    sea.add_argument("--location", help="County, civil district, or church area (exact site spelling)")
    sea.add_argument("--year-start", type=int)
    sea.add_argument("--year-end", type=int)
    sea.add_argument("--exact", action="store_true", help="Exact name matches only")
    sea.add_argument("--mother-surname")
    sea.add_argument("--spouse-given")
    sea.add_argument("--spouse-surname")
    sea.add_argument("--parent-given")
    sea.add_argument("--parent-surname")
    sea.add_argument("--page", type=int, default=1)
    sea.set_defaults(func=run_search)

    view = sub.add_parser("view", help="Read index fields from a record view page")
    view.add_argument("record_id", help="cima-… id or full view URL")
    view.set_defaults(func=run_view)

    pdf = sub.add_parser("pdf", help="Download a civil register PDF (path from view page)")
    pdf.add_argument("path", help="/files/civil/… .pdf")
    pdf.add_argument("-o", "--output", required=True)
    pdf.set_defaults(func=run_pdf)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
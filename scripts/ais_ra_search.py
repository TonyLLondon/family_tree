#!/usr/bin/env python3
"""Estonian National Archives AIS catalogue (ais.ra.ee).

    scripts/ais_ra_search.py units --title Stump [--size 20]
    scripts/ais_ra_search.py units --refcode TLA.237 [--size 20]
    scripts/ais_ra_search.py view 200250523875
    scripts/ais_ra_search.py family --last-name Erbe --admin-unit 10990372

Paced GET (catalogue HTML). User approved automated use; see policies/automated-source-access.md § AIS.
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

BASE = "https://ais.ra.ee"
STAMP = os.path.expanduser("~/.cache/family_tree/ais_ra_last_request")
PAUSE = 10.0
UA = "family_tree/ais_ra_search (+vault research)"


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
        body = exc.read(600).decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code}: {body[:300]}") from exc


def strip_tags(fragment: str) -> str:
    text = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def parse_unit_rows(body: str) -> list[str]:
    rows = []
    for m in re.finditer(
        r'href="(/en/description-unit/view\?id=(\d+))"[^>]*>(.*?)</a>',
        body,
        re.S,
    ):
        title = strip_tags(m.group(3))
        rows.append(f"{m.group(2)}\t{title[:200]}")
    if rows:
        return rows
    for m in re.finditer(r"/en/description-unit/view\?id=(\d+)", body):
        rows.append(m.group(1))
    return rows


def cmd_units(args: argparse.Namespace) -> None:
    params: dict[str, str | int] = {"size": args.size}
    if args.title:
        params["title"] = args.title
    if args.refcode:
        params["refcode"] = args.refcode
    if args.creator:
        params["creator"] = args.creator
    url = f"{BASE}/en/description-unit/search?{urllib.parse.urlencode(params)}"
    body = get(url)
    rows = parse_unit_rows(body)
    print(f"{len(rows)} hits (parsed)\n")
    for line in rows[: args.size]:
        print(line)


def cmd_view(args: argparse.Namespace) -> None:
    url = f"{BASE}/en/description-unit/view?id={urllib.parse.quote(args.unit_id)}"
    body = get(url)
    main = re.search(r"<main[^>]*>(.*?)</main>", body, re.S)
    block = main.group(1) if main else body
    for row in re.finditer(r"<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>", block, re.S):
        print(f"{strip_tags(row.group(1))}: {strip_tags(row.group(2))[:500]}")
    if not re.search(r"<dt", block):
        print(strip_tags(block)[:4000])


def cmd_family(args: argparse.Namespace) -> None:
    params = {"last_name": args.last_name, "size": args.size}
    if args.admin_unit:
        params["admin_unit"] = args.admin_unit
    if args.first_name:
        params["first_name"] = args.first_name
    url = f"{BASE}/en/content/family/search?{urllib.parse.urlencode(params)}"
    body = get(url)
    for row in parse_unit_rows(body):
        print(row)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    units = sub.add_parser("units", help="Description-unit search")
    units.add_argument("--title")
    units.add_argument("--refcode")
    units.add_argument("--creator")
    units.add_argument("--size", type=int, default=25)
    units.set_defaults(func=cmd_units)

    view = sub.add_parser("view", help="Single description unit")
    view.add_argument("unit_id")
    view.set_defaults(func=cmd_view)

    fam = sub.add_parser("family", help="1926–1949 family register search")
    fam.add_argument("--last-name", required=True)
    fam.add_argument("--first-name")
    fam.add_argument("--admin-unit", help="Tallinn admin unit id, e.g. 10990372")
    fam.add_argument("--size", type=int, default=25)
    fam.set_defaults(func=cmd_family)

    args = parser.parse_args()
    if args.command == "units" and not (args.title or args.refcode or args.creator):
        parser.error("units needs --title, --refcode, or --creator")
    args.func(args)


if __name__ == "__main__":
    main()
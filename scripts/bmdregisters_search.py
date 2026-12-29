#!/usr/bin/env python3
"""Free name search of bmdregisters.co.uk (TNA non-parochial registers, RG 4-8).

Only the free result list is read: forename, surname, year, event, place and
piece number. Full details and page images cost credits and are never requested.
Terms: personal family research only. No login or cookie is needed to search.

    scripts/bmdregisters_search.py --surname Grave --forename Joseph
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

SEARCH = "https://bmdregisters.co.uk/search/advanced/bmd/non-conformist/"
MIN_INTERVAL = 10.0
LAST_REQUEST = Path.home() / ".cache/family_tree/bmdregisters_last_request"
EVENTS = {"": "", "births": "b", "marriages": "m", "deaths": "d"}


def fetch(params: dict) -> str:
    LAST_REQUEST.parent.mkdir(parents=True, exist_ok=True)
    if LAST_REQUEST.exists():
        time.sleep(max(0.0, MIN_INTERVAL - (time.time() - LAST_REQUEST.stat().st_mtime)))
    request = urllib.request.Request(
        SEARCH + "?" + urllib.parse.urlencode(params),
        headers={"User-Agent": "family-history-research"},
    )
    LAST_REQUEST.touch()
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        sys.exit(f"HTTP {error.code} from bmdregisters.co.uk: stop and read the page")


def rows(page: str) -> list[list[str]]:
    out = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        cells = [
            " ".join(html.unescape(re.sub(r"<[^>]+>", "", cell)).split())
            for cell in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        ]
        cells = [c for c in cells if c]
        if len(cells) >= 4:
            out.append(cells)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--surname", required=True, help="matched phonetically")
    parser.add_argument("--forename", default="", help="matched exactly")
    parser.add_argument("--event", default="", choices=EVENTS)
    parser.add_argument("--page", type=int, default=1, help="one page per run")
    args = parser.parse_args()

    params = {"fn": args.forename, "fn_ph": "ex", "sn": args.surname,
              "sn_ph": "ph", "event": EVENTS[args.event], "a": "Search"}
    if args.page > 1:
        params.update({"page": args.page, "route": "bmd/non-conformist/"})
    page = fetch(params)

    found = re.search(r"Found (\d+) Results", page)
    print(f"{found.group(1) if found else 'No count:'} results, page {args.page}")
    for cells in rows(page):
        print(" | ".join(cells))


if __name__ == "__main__":
    main()

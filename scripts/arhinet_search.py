#!/usr/bin/env python3
"""Croatian archival catalogues — ARHiNET and HAIS (arhiv.hr).

    scripts/arhinet_search.py record 1_15119
    scripts/arhinet_search.py search "Addobbati"
    scripts/arhinet_search.py hais "Grisogono"

DNS for arhinet.arhiv.hr has been flaky; script tries HAIS when ARHiNET fails.
Browser-fleet. See policies/automated-source-access.md § ARHiNET / HAIS.
"""
from __future__ import annotations

import argparse
import urllib.parse

import fleet_browser

ARHINET = "https://arhinet.arhiv.hr"
HAIS = "https://hais.arhiv.hr/HDA"

JS_RECORD = """() => {
  const t = (document.querySelector('#main, main, .record, body') || document.body).innerText;
  return t.replace(/\\s+/g, ' ').trim().slice(0, 6000);
}"""

JS_SEARCH = """async (query) => {
  const inp = document.querySelector('input[type="search"], input[name="search"], #searchText');
  if (inp) {
    inp.value = query;
    inp.form?.requestSubmit?.();
    await new Promise(r => setTimeout(r, 5000));
  }
  const rows = [...document.querySelectorAll('a[href*="ItemId"], a[href*="details"]')]
    .slice(0, 20)
    .map(a => a.href + '\\t' + a.innerText.replace(/\\s+/g, ' ').slice(0, 90));
  return rows.join('\\n') || document.body.innerText.slice(0, 2500);
}"""


def record(args, browser: fleet_browser.Browser) -> None:
    item = args.item_id.replace(" ", "")
    if not item.startswith("1_"):
        item = f"1_{item}"
    url = f"{ARHINET}/details.aspx?ItemId={urllib.parse.quote(item)}"
    try:
        print(browser.read(url, JS_RECORD, tries=12))
    except SystemExit:
        url2 = f"{HAIS}/details.aspx?ItemId={urllib.parse.quote(item)}"
        print(browser.read(url2, JS_RECORD, tries=12))


def search(args, browser: fleet_browser.Browser) -> None:
    q = urllib.parse.quote(args.query)
    url = f"{ARHINET}/search.aspx?search={q}"
    try:
        print(browser.read(url, f"async () => ({JS_SEARCH})({args.query!r})", tries=12))
    except SystemExit:
        url2 = f"{HAIS}/search.aspx?search={q}"
        print(browser.read(url2, f"async () => ({JS_SEARCH})({args.query!r})", tries=12))


def hais(args, browser: fleet_browser.Browser) -> None:
    browser.pace()
    fleet_browser.fleet("fleet_navigate", lease_token=browser.lease, url=HAIS, wait_until="load")
    browser.wait(4)
    print(browser.evaluate(f"async () => ({JS_SEARCH})({args.query!r})"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    rec = sub.add_parser("record")
    rec.add_argument("item_id", help="ARHiNET ItemId, e.g. 1_15119")
    rec.set_defaults(func=record)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.set_defaults(func=search)

    h = sub.add_parser("hais", help="Search on hais.arhiv.hr/HDA only")
    h.add_argument("query")
    h.set_defaults(func=hais)

    args = parser.parse_args()
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("arhinet", profile="arhinet") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
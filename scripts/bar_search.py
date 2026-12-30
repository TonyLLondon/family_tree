#!/usr/bin/env python3
"""Swiss Federal Archives search (www.recherche.bar.admin.ch).

    scripts/bar_search.py search Stump
    scripts/bar_search.py unit 32253377

Load ``/recherche/`` first (no ``#/`` on first navigate). Search uses ``#searchFieldInput``
and ``button.btn-search``. Records: set ``location.hash`` to ``#/en/archive/unit/<id>``.

Angular SPA; profile ``bar``. See policies/automated-source-access.md § Swiss Federal Archives.
"""
from __future__ import annotations

import argparse

import fleet_browser

BASE = "https://www.recherche.bar.admin.ch/recherche/"

JS_SEARCH_SUBMIT = """(query) => {
  const inp = document.querySelector('#searchFieldInput');
  if (!inp) return false;
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(inp, query);
  inp.dispatchEvent(new Event('input', {bubbles: true}));
  document.querySelector('button.btn-search')?.click();
  return true;
}"""

JS_SEARCH_RESULTS = """() => {
  const rows = [...document.querySelectorAll('a[href*="archive/unit"]')]
    .map(a => a.href + '\\t' + a.innerText.replace(/\\s+/g, ' ').trim().slice(0, 120));
  if (rows.length) return [...new Set(rows)].slice(0, 30).join('\\n');
  const t = document.body.innerText.replace(/\\s+/g, ' ').trim();
  const mark = t.search(/Copy permalink/i);
  return mark >= 0 ? t.slice(mark, mark + 3500) : t.slice(0, 3500);
}"""

JS_UNIT_HASH = """(unitId) => {
  location.hash = '#/en/archive/unit/' + unitId;
  return location.href;
}"""

JS_UNIT_BODY = """() => {
  return (document.querySelector('main, app-root, .detail') || document.body)
    .innerText.replace(/\\s+/g, ' ').trim().slice(0, 7000);
}"""


def _open_home(browser: fleet_browser.Browser) -> None:
    browser.navigate(BASE.rstrip("/") + "/")


def cmd_search(args, browser: fleet_browser.Browser) -> None:
    _open_home(browser)
    browser.wait(4)
    if not browser.evaluate(f"() => ({JS_SEARCH_SUBMIT})({args.query!r})"):
        raise SystemExit("#searchFieldInput or button.btn-search not found on BAR home")
    browser.wait(9)
    print(browser.evaluate(JS_SEARCH_RESULTS))


def cmd_unit(args, browser: fleet_browser.Browser) -> None:
    _open_home(browser)
    browser.wait(3)
    browser.evaluate(f"() => ({JS_UNIT_HASH})({args.unit_id!r})")
    browser.wait(9)
    print(browser.evaluate(JS_UNIT_BODY))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.set_defaults(func=cmd_search)

    unit = sub.add_parser("unit", help="Open archive unit by BAR id (hash navigation)")
    unit.add_argument("unit_id")
    unit.set_defaults(func=cmd_unit)

    args = parser.parse_args()
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("bar", profile="bar") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
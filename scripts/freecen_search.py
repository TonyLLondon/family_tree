#!/usr/bin/env python3
"""FreeCEN — free UK census index 1841–1911 (freecen.org.uk).

Sister site to FreeREG; the search form is JavaScript-driven, so it runs through
browser-fleet Chrome (profile ``freecen``), at least **10 seconds** apart. No
login. Use only as a finding aid, not bulk reproduction of census extracts.
Policy: policies/automated-source-access.md.

    scripts/freecen_search.py search --last-name Knecht
    scripts/freecen_search.py search --first-name George --county LND --place "St Pancras" --census-year 1891
    scripts/freecen_search.py search --first-name George --county LND --place "St Pancras" --census-year 1891 --sex M --age 62 --birth-county OVF
    scripts/freecen_search.py search --last-name Glasscock --first-name Eliza --county LND,MDX --birth-from 1826 --birth-to 1845
    scripts/freecen_search.py record /search_records/…
"""
from __future__ import annotations

import argparse
import json
import re
import time

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0

NEW_URL = "https://www.freecen.org.uk/search_queries/new"
BASE = "https://www.freecen.org.uk"
WAIT_RESULT_SEC = 22
PLACE_WAIT_SEC = 12

COVERAGE_WARNING = (
    "Coverage warning: FreeCEN is patchy (many districts/years missing). "
    "London (City) 1861 has 0 pieces; Islington has no transcribed years. "
    "A nil hit may mean no transcription, not proof the person was absent. "
    "See freecen.org.uk Records for district/year coverage."
)

REJECT_COOKIES = """() => {
  const btn = [...document.querySelectorAll('button, input[type=submit], a, [role=button]')].find(
    el => /^reject$/i.test((el.innerText || el.value || '').trim())
  );
  if (btn) { btn.click(); return true; }
  return false;
}"""

FILL_SEARCH = """(opts) => {
  const setVal = (id, val) => {
    const el = document.getElementById(id);
    if (!el || val === '' || val == null) return;
    el.focus();
    el.value = val;
    el.dispatchEvent(new Event('input', {bubbles: true}));
    el.dispatchEvent(new Event('change', {bubbles: true}));
  };
  setVal('last_name', opts.last_name);
  setVal('first_name', opts.first_name);
  setVal('start_year', opts.birth_from);
  setVal('end_year', opts.birth_to);
  setVal('occupation', opts.occupation);
  setVal('search_query_sex', opts.sex);
  const missing = [];
  const pick = (id, codes) => {
    const el = document.getElementById(id);
    for (const o of el.options) o.selected = codes.includes(o.value);
    for (const c of codes) if (![...el.options].some(o => o.value === c)) missing.push(c);
    el.dispatchEvent(new Event('change', {bubbles: true}));
  };
  if (opts.birth_county) pick('search_query_birth_chapman_codes', opts.birth_county.split(','));
  if (opts.census_year) {
    const y = document.getElementById('search_query_record_type');
    if (y) { y.value = opts.census_year; y.dispatchEvent(new Event('change', {bubbles: true})); }
  }
  if (opts.county) pick('search_query_chapman_codes', opts.county.split(','));
  const near = document.getElementById('search_query_search_nearby_places');
  if (near) { near.checked = !!opts.nearby; near.dispatchEvent(new Event('change', {bubbles: true})); }
  const fuzzy = document.getElementById('search_query_fuzzy');
  if (fuzzy) { fuzzy.checked = !!opts.fuzzy; fuzzy.dispatchEvent(new Event('change', {bubbles: true})); }
  return missing.length ? 'unknown county code: ' + missing.join(', ') : 'filled';
}"""

PICK_PLACE = """(needle) => {
  const p = document.getElementById('search_query_freecen2_place_ids');
  if (!p || !needle) return 'no place select';
  const n = needle.toLowerCase();
  const o = [...p.options].find(x => x.value && x.text.toLowerCase().includes(n));
  if (!o) return 'place not found: ' + [...p.options].slice(0, 12).map(x => x.text).join(' | ');
  p.value = o.value;
  p.dispatchEvent(new Event('change', {bubbles: true}));
  return o.text;
}"""

CLICK_SEARCH = """() => {
  const btn = document.getElementById('freecen_search_button')
    || [...document.querySelectorAll('input[type=submit], button')].find(
      el => /^search$/i.test((el.value || el.innerText || '').trim())
    );
  if (!btn) return 'no button';
  btn.click();
  return 'clicked';
}"""

READ_RESULTS = """() => {
  const t = document.body.innerText;
  if (/Too Many|Access denied|captcha/i.test(t)) return 'REFUSAL:' + t.slice(0, 400);
  const m = t.match(/We found (?:more than )?(\\d+) Results?/i);
  if (!m) return '';
  let out = m[0];
  if (m[1] === '0') return out + '\\nURL: ' + location.href;
  if (/more than 1000/i.test(t)) out += ' (cap — narrow with surname, year, or place)';
  const tables = [...document.querySelectorAll('table')];
  const table = tables.find(tbl => /individual|census county|view button/i.test(tbl.innerText));
  if (table) out += '\\n' + table.innerText.replace(/\\s+\\n/g, '\\n').trim();
  else {
    const i = t.indexOf(m[0]);
    const end = t.indexOf('While most other genealogy', i);
    out += '\\n' + t.slice(i, end > i ? end : i + 4000).trim();
  }
  const links = [...document.querySelectorAll('a[href*="/search_records/"]')]
    .map(a => a.getAttribute('href')).filter(Boolean);
  const uniq = [...new Set(links)].slice(0, 20);
  if (uniq.length) out += '\\nRECORD PATHS: ' + uniq.join(' ; ');
  return out + '\\nURL: ' + location.href;
}"""

READ_RECORD = """() => {
  const t = document.body.innerText;
  if (/Too Many|Access denied|captcha/i.test(t)) return 'REFUSAL:' + t.slice(0, 400);
  let start = t.search(/Piece\\s+Enumeration District/i);
  if (start < 0) start = t.search(/Surname\\s+Forenames\\s+Relationship/i);
  if (start < 0) start = 0;
  let end = t.indexOf('If you believe there to be an error', start);
  if (end < 0) end = t.indexOf('While most other genealogy sites', start);
  if (end < 0) end = start + 5000;
  return t.slice(start, end).replace(/\\n\\s*\\n+/g, '\\n').trim() + '\\nURL: ' + location.href;
}"""


def reject_cookies(browser: Browser) -> None:
    browser.evaluate(REJECT_COOKIES)
    time.sleep(1)


def wait_for_places(browser: Browser) -> int:
    for _ in range(PLACE_WAIT_SEC):
        time.sleep(1)
        n = browser.evaluate(
            "() => [...document.getElementById('search_query_freecen2_place_ids')?.options || []]"
            ".filter(o => o.value).length"
        )
        if n > 1:
            return int(n)
    return 0


def wait_for_results(browser: Browser) -> str:
    href = ""
    for _ in range(WAIT_RESULT_SEC):
        time.sleep(1)
        href = browser.evaluate("() => location.href")
        if re.search(r"/search_queries/(?!new(?:\?|$))[^/?#]+/?$", href):
            if browser.evaluate("() => /We found/i.test(document.body.innerText)"):
                return href
    raise SystemExit(f"Timed out waiting for results (last URL: {href})")


def run_search(browser: Browser, spec: dict) -> str:
    browser.navigate(NEW_URL, settle=False)
    time.sleep(2)
    reject_cookies(browser)
    filled = browser.evaluate(f"() => ({FILL_SEARCH})({json.dumps(spec)})")
    if filled != "filled":
        raise SystemExit(filled)
    time.sleep(1)
    if spec.get("county") and spec.get("place"):
        if not wait_for_places(browser):
            raise SystemExit("Place list did not load after county change")
        place_msg = browser.evaluate(f"() => ({PICK_PLACE})({json.dumps(spec['place'])})")
        if place_msg.startswith("place not found"):
            raise SystemExit(place_msg)
        time.sleep(1)
    browser.evaluate(CLICK_SEARCH)
    wait_for_results(browser)
    for _ in range(8):
        time.sleep(1)
        text = browser.evaluate(READ_RESULTS)
        if text and not text.startswith("REFUSAL:") and "We found" in text:
            if re.search(r"We found 0 Results?", text, re.I):
                text += "\n\n" + COVERAGE_WARNING
            return text
    snippet = browser.evaluate("() => document.body.innerText.slice(0, 500)")
    raise SystemExit(f"Could not read results: {snippet}")


def record_url(path: str) -> str:
    path = path.strip()
    if path.startswith("http"):
        return path
    if not path.startswith("/"):
        path = "/" + path
    return BASE + path


def run_record(browser: Browser, path: str) -> str:
    url = record_url(path)
    browser.navigate(url, settle=False)
    time.sleep(3)
    text = browser.evaluate(READ_RECORD)
    if text.startswith("REFUSAL:"):
        raise SystemExit(text)
    if not text or len(text) < 40:
        snippet = browser.evaluate("() => document.body.innerText.slice(0, 500)")
        raise SystemExit(f"Could not read household: {snippet}")
    return text


def search_cmd(args: argparse.Namespace, browser: Browser) -> None:
    if not args.last_name and not (args.first_name and args.county and args.place):
        raise SystemExit(
            "Without --last-name, give --first-name, --county, and --place "
            "(FreeCEN requires forename + county + place when surname is empty)."
        )
    if args.nearby and not args.place:
        raise SystemExit("--nearby needs --place")
    if args.place and "," in args.county:
        raise SystemExit("--place needs a single --county")
    if args.occupation and args.nearby:
        raise SystemExit(
            "--occupation with --nearby hangs browser-fleet past its time limit; "
            "run with one or the other."
        )
    birth_from, birth_to = args.birth_from, args.birth_to
    if args.age is not None:
        if not args.census_year or birth_from or birth_to:
            raise SystemExit("--age needs --census-year, and replaces --birth-from/--birth-to")
        born = args.census_year - args.age
        birth_from, birth_to = born - args.age_margin, born + args.age_margin
    spec = {
        "last_name": args.last_name or "",
        "first_name": args.first_name or "",
        "census_year": str(args.census_year) if args.census_year else "",
        "county": args.county or "",
        "place": args.place or "",
        "fuzzy": args.fuzzy,
        "nearby": args.nearby,
        "sex": args.sex,
        "birth_from": str(birth_from or ""),
        "birth_to": str(birth_to or ""),
        "birth_county": args.birth_county,
        "occupation": args.occupation,
    }
    label = " ".join(
        x
        for x in (
            args.first_name,
            args.last_name,
            str(args.census_year) if args.census_year else "all years",
            args.county or "all counties",
            args.place or "",
            "fuzzy" if args.fuzzy else "",
            "and nearby" if args.nearby else "",
            args.sex,
            f"b. {birth_from or ''}-{birth_to or ''}" if birth_from or birth_to else "",
            f"born in {args.birth_county}" if args.birth_county else "",
            args.occupation,
        )
        if x
    )
    print(f"##### {label}\n{run_search(browser, spec)}\n", flush=True)


def record_cmd(args: argparse.Namespace, browser: Browser) -> None:
    for path in args.paths:
        print(f"##### {path}\n{run_record(browser, path)}\n", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    one = sub.add_parser("search", help="Run one census index search")
    one.add_argument("--last-name", default="")
    one.add_argument("--first-name", default="")
    one.add_argument(
        "--census-year",
        type=int,
        default=0,
        help="1841–1911, or omit for all census years",
    )
    one.add_argument(
        "--county",
        default="",
        metavar="CODE",
        help="Chapman county code, or several with commas (LND,MDX); one only with --place",
    )
    one.add_argument(
        "--place",
        default="",
        help="Place name substring after county is selected (e.g. St Pancras)",
    )
    one.add_argument(
        "--nearby", action="store_true", help="With --place: also its nearest 100 places with data"
    )
    one.add_argument("--sex", choices=("M", "F"), default="")
    one.add_argument("--birth-from", type=int, default=0, metavar="YEAR")
    one.add_argument("--birth-to", type=int, default=0, metavar="YEAR")
    one.add_argument("--age", type=int, help="Age at the census; sets the birth years")
    one.add_argument("--age-margin", type=int, default=3, metavar="YEARS")
    one.add_argument(
        "--birth-county", default="", metavar="CODE", help="Birth county code(s), with commas"
    )
    one.add_argument("--occupation", default="", help="Occupation text, e.g. stoker")
    one.add_argument("--fuzzy", action="store_true", help="Soundex on names")
    one.set_defaults(func=search_cmd)

    two = sub.add_parser("record", help="Open one household from /search_records/…")
    two.add_argument("paths", nargs="+", help="Record path or full URL")
    two.set_defaults(func=record_cmd)

    args = parser.parse_args()
    with Browser("freecen", profile="freecen") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""FreeREG — free UK parish register index (freereg.org.uk).

The search form is JavaScript-driven, so it runs through browser-fleet Chrome
(profile ``freereg``), at least **10 seconds** apart across runs. No login.
Use only as a finding aid: index hits for vault notes, not bulk reproduction of
register extracts. Policy: policies/automated-source-access.md.

    scripts/freereg_search.py search --last-name Knecht --start-year 1850 --end-year 1880 -c LND -c MDX --inclusive
    scripts/freereg_search.py search --last-name Knecht --first-name Eliza --fuzzy --start-year 1850 --end-year 1880 -c LND -c MDX --inclusive
"""
from __future__ import annotations

import argparse
import json
import re
import time

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0

NEW_URL = "https://www.freereg.org.uk/search_queries/new"
GAP = 10
WAIT_RESULT_SEC = 18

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
  setVal('start_year', opts.start_year);
  setVal('end_year', opts.end_year);
  const sel = document.getElementById('search_query_chapman_codes');
  if (sel && opts.counties && opts.counties.length) {
    for (const o of sel.options) { o.selected = false; }
    for (const code of opts.counties.slice(0, 3)) {
      const o = [...sel.options].find(x => x.value === code);
      if (o) o.selected = true;
    }
    sel.dispatchEvent(new Event('change', {bubbles: true}));
  }
  const rt = opts.record_type || 'all';
  const radio = document.getElementById(rt === 'all' ? 'all' : rt);
  if (radio) radio.click();
  const inc = document.getElementById('search_query_inclusive');
  if (inc) { inc.checked = !!opts.inclusive; inc.dispatchEvent(new Event('change', {bubbles: true})); }
  const fuzzy = document.getElementById('search_query_fuzzy');
  if (fuzzy) { fuzzy.checked = !!opts.fuzzy; fuzzy.dispatchEvent(new Event('change', {bubbles: true})); }
  return location.pathname;
}"""

CLICK_SEARCH = """() => {
  const btn = document.getElementById('freereg_search_button')
    || document.querySelector('input[type=submit][value*=Search], button#search');
  if (!btn) return 'no button';
  btn.click();
  return 'clicked';
}"""

READ_RESULTS = """() => {
  const t = document.body.innerText;
  if (/Too Many|Access denied|captcha/i.test(t)) return 'REFUSAL:' + t.slice(0, 400);
  const m = t.match(/We found (\\d+) Results?/i);
  if (!m) return '';
  let out = m[0];
  const tables = [...document.querySelectorAll('table')];
  const table = tables.find(tbl => /surname|forename|view button/i.test(tbl.innerText));
  if (table) out += '\\n' + table.innerText.replace(/\\s+\\n/g, '\\n').trim();
  else {
    const i = t.indexOf(m[0]);
    const end = t.indexOf('No results found', i);
    const end2 = t.indexOf('Advertisement', i);
    const stop = [end, end2].filter(x => x > i).sort((a,b) => a-b)[0] || i + 2500;
    out += '\\n' + t.slice(i, stop).trim();
  }
  const links = [...document.querySelectorAll('a[href*="/search_records/"]')].map(a => a.href);
  if (links.length) out += '\\nRecords:\\n' + [...new Set(links)].join('\\n');
  return out + '\\nURL: ' + location.href;
}"""

READ_RECORD = """() => {
  const t = document.body.innerText;
  if (/Too Many|Access denied|captcha/i.test(t)) return 'REFUSAL:' + t.slice(0, 400);
  return [...document.querySelectorAll('table')].map(x => x.innerText.trim()).join('\\n\\n');
}"""


def run_search(browser: Browser, spec: dict) -> str:
    browser.navigate(NEW_URL, settle=False)
    time.sleep(2)
    browser.evaluate(REJECT_COOKIES)
    time.sleep(1)
    browser.evaluate(f"() => ({FILL_SEARCH})({json.dumps(spec)})")
    time.sleep(1)
    browser.evaluate(CLICK_SEARCH)
    href = ""
    for _ in range(WAIT_RESULT_SEC):
        time.sleep(1)
        href = browser.evaluate("() => location.href")
        if re.search(r"/search_queries/(?!new(?:\?|$))[^/?#]+/?$", href):
            break
    else:
        raise SystemExit(f"Timed out waiting for results page (last URL: {href})")
    text = ""
    for _ in range(10):
        time.sleep(1)
        text = browser.evaluate(READ_RESULTS)
        if text and not text.startswith("REFUSAL:") and "We found" in text:
            break
    if text.startswith("REFUSAL:"):
        raise SystemExit(text)
    if not text:
        snippet = browser.evaluate("() => document.body.innerText.slice(0, 500)")
        raise SystemExit(f"Could not read results: {snippet}")
    return text


def search_cmd(args: argparse.Namespace, browser: Browser) -> None:
    spec = {
        "last_name": args.last_name or "",
        "first_name": args.first_name or "",
        "start_year": str(args.start_year) if args.start_year else "",
        "end_year": str(args.end_year) if args.end_year else "",
        "counties": args.county[:3],
        "record_type": args.record_type,
        "inclusive": args.inclusive,
        "fuzzy": args.fuzzy,
    }
    label = " ".join(
        x for x in (
            args.first_name,
            args.last_name,
            f"{args.start_year or '?'}-{args.end_year or '?'}",
            "+".join(args.county) or "all counties",
            args.record_type,
            "inclusive" if args.inclusive else "",
            "fuzzy" if args.fuzzy else "",
        )
        if x
    )
    print(f"##### {label}\n{run_search(browser, spec)}\n", flush=True)


def record_cmd(args: argparse.Namespace, browser: Browser) -> None:
    browser.navigate(args.url, settle=False)
    time.sleep(3)
    text = browser.evaluate(READ_RECORD)
    if not text or text.startswith("REFUSAL:"):
        raise SystemExit(text or "No record table on that page")
    print(text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("search", help="Run one parish-register search")
    one.add_argument("--last-name", default="", help="Surname (required unless forename + one county + place)")
    one.add_argument("--first-name", default="")
    one.add_argument("--start-year", type=int, default=0, help="YYYY")
    one.add_argument("--end-year", type=int, default=0, help="YYYY")
    one.add_argument(
        "-c",
        "--county",
        action="append",
        default=[],
        metavar="CODE",
        help="Chapman county code (up to three, e.g. LND, MDX)",
    )
    one.add_argument(
        "--record-type",
        choices=("all", "ba", "ma", "bu"),
        default="all",
        help="ba=baptism, ma=marriage, bu=burial",
    )
    one.add_argument("--inclusive", action="store_true", help="Family members (spouse/parent, etc.)")
    one.add_argument("--fuzzy", action="store_true", help="Soundex on surname and forename")
    one.set_defaults(func=search_cmd)
    rec = sub.add_parser("record", help="Read one record page listed by search")
    rec.add_argument("url", help="Full /search_records/ address")
    rec.set_defaults(func=record_cmd)
    args = parser.parse_args()
    with Browser("freereg", profile="freereg") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""CASCAT — Cumbria Archives catalogue (archiveweb.cumbria.gov.uk/CalmView).

    scripts/cascat.py search "Birkfield Firbank"
    scripts/cascat.py record "WDFCF/1/12"
    scripts/cascat.py record "WPR 93/E 14"

CalmView record URLs use ``Record.aspx?src=CalmView.Catalog&id=…`` where ``id``
is the archive reference (slashes as ``%2f``). Legacy piece numbers from TNA
Discovery (e.g. ``WDFCF 1/12``) may not match the current hierarchy after
re-cataloguing; use ``search`` when ``record`` reports the entry is missing.

Pages are read through browser-fleet (profile ``cascat``), **10 s** apart, one
search or record per run. Stop at the first refusal. Policy:
policies/automated-source-access.md.
"""
from __future__ import annotations

import argparse
import re
from urllib.parse import quote, quote_plus

import fleet_browser

BASE = "https://archiveweb.cumbria.gov.uk/CalmView"
SRC = "CalmView.Catalog"

REFUSAL_RE = re.compile(
    r"problem searching the database|Too Many Requests|Access denied|captcha",
    re.I,
)

JS_SEARCH = r"""() => {
  const t = document.body.innerText;
  if (/problem searching the database/i.test(t)) {
    return 'REFUSAL: ' + t.match(/problem searching[^\n]*/i)[0];
  }
  if (/Too Many Requests|Access denied/i.test(t)) return 'REFUSAL: ' + t.slice(0, 400);
  const tbl = document.querySelector('table.overview');
  const links = [...document.querySelectorAll('a[href*="Record.aspx"]')]
    .map(a => a.textContent.trim()).filter(Boolean);
  let body = tbl ? tbl.innerText : t;
  const i = body.search(/Related Results|No results|records found|0 records/i);
  if (i > 0) body = body.slice(i);
  body = body.replace(/\n\s*\n+/g, '\n').slice(0, 8000);
  return body + (links.length ? '\nRECORD LINKS: ' + links.join(' ; ') : '');
}"""

JS_RECORD = r"""() => {
  const t = document.body.innerText;
  if (/does not exist in this database/i.test(t)) {
    const m = t.match(/Record[^\n]+does not exist[^\n]*/i);
    return m ? m[0] : 'Record does not exist in this database.';
  }
  if (/problem searching the database/i.test(t)) {
    return 'REFUSAL: ' + t.match(/problem searching[^\n]*/i)[0];
  }
  if (/Too Many Requests|Access denied/i.test(t)) return 'REFUSAL: ' + t.slice(0, 400);
  const tbl = document.querySelector('table.summary');
  if (tbl) return tbl.innerText.replace(/\n\s*\n+/g, '\n').slice(0, 6000);
  if (/Reference/i.test(t)) return t.replace(/\n\s*\n+/g, '\n').slice(0, 6000);
  return '';
}"""


def calm_id(reference: str) -> str:
    """Encode an archive reference for CalmView ``Record.aspx?id=``."""
    ref = " ".join(reference.split())
    m = re.fullmatch(r"([A-Za-z]{2,})\s+(\d[\d/]*)", ref)
    if m:
        ref = f"{m.group(1)}/" + m.group(2)
    enc = quote(ref, safe="")
    if re.fullmatch(r"[A-Za-z]+/\d", ref):
        enc = enc.replace("%2F", "%2f")
    return enc


def record_url(reference: str) -> str:
    return f"{BASE}/Record.aspx?src={SRC}&id={calm_id(reference)}"


def search_url(query: str) -> str:
    return f"{BASE}/Overview.aspx?q={quote_plus(query)}&src={SRC}"


def check_output(text: str) -> None:
    if text.startswith("REFUSAL:") or REFUSAL_RE.search(text):
        raise SystemExit(f"Refused. Stop and report it:\n{text}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["search", "record"])
    parser.add_argument("terms", nargs="+", help="search phrase or archive reference")
    args = parser.parse_args()

    fleet_browser.PAUSE = 10.0
    with fleet_browser.Browser("cascat", profile="cascat") as browser:
        for term in args.terms:
            print(f"\n=== {term}")
            if args.command == "search":
                url = search_url(term)
            else:
                url = record_url(term)
            print(f"URL: {url}")
            out = browser.read(url, JS_RECORD if args.command == "record" else JS_SEARCH, settle=False)
            check_output(out)
            print(out)


if __name__ == "__main__":
    main()
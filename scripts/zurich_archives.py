#!/usr/bin/env python3
"""Zürich State Archives search portal (suche.staatsarchiv.djiktzh.ch).

    scripts/zurich_archives.py search Stump
    scripts/zurich_archives.py detail 335151

Browser-fleet (ASP.NET UI). See policies/automated-source-access.md § Zürich State Archives.
"""
from __future__ import annotations

import argparse
import urllib.parse

import fleet_browser

BASE = "https://suche.staatsarchiv.djiktzh.ch"

JS_SUBMIT = """(query) => {
  const byLabel = [...document.querySelectorAll('label')].map(l => {
    const t = (l.innerText || '').toLowerCase();
    if (!/volltext|full text|texte intégral|testo integrale/.test(t)) return null;
    if (l.htmlFor) return document.getElementById(l.htmlFor);
    return l.querySelector('input');
  }).find(Boolean);
  const inp = document.getElementById('ctl00_cntMainArea_txtVolltext')
    || document.querySelector('input[name*="txtVolltext"], input[id*="Volltext"], input[name*="Volltext"]')
    || byLabel
    || [...document.querySelectorAll('input[type="text"]')].find(i => i.offsetParent && !i.disabled);
  if (!inp) return false;
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(inp, query);
  inp.dispatchEvent(new Event('input', {bubbles: true}));
  inp.dispatchEvent(new Event('change', {bubbles: true}));
  const btn = document.getElementById('ctl00_cntMainArea_btVolltextSuche')
    || document.querySelector('input[id*="btVolltext"], input[name*="btVolltext"]')
    || document.querySelector(
      'input[type="submit"][value*="Search"], input[type="submit"][value*="Suchen"], input[type="submit"]'
    );
  if (btn) btn.click();
  return true;
}"""

JS_RESULTS = """() => {
  const rows = [];
  for (const a of document.querySelectorAll('a[href*="detail.aspx"]')) {
    const label = a.innerText.replace(/\\s+/g, ' ').trim();
    if (label.length < 3) continue;
    rows.push(a.getAttribute('href') + '\\t' + label.slice(0, 120));
  }
  if (rows.length) return rows.slice(0, 25).join('\\n');
  const t = document.body.innerText.replace(/\\s+/g, ' ').trim();
  const idx = t.search(/Treffer|Suchergebnis|result|no entries/i);
  return idx >= 0 ? t.slice(idx, idx + 2800) : t.slice(0, 2800);
}"""

JS_DETAIL = """() => {
  const t = (document.querySelector('#content, main, .detail') || document.body).innerText;
  return t.replace(/\\s+/g, ' ').trim().slice(0, 5500);
}"""


def search(args, browser: fleet_browser.Browser) -> None:
    browser.resize(1440, 900)
    browser.navigate(f"{BASE}/volltextsuche.aspx")
    browser.wait(3)
    ok = browser.evaluate(f"() => ({JS_SUBMIT})({args.query!r})")
    if not ok:
        raise SystemExit("Full-text search field not found on volltextsuche.aspx")
    for _ in range(10):
        browser.wait(2)
        text = browser.evaluate(JS_RESULTS)
        if text and "detail.aspx" in text.lower():
            print(text)
            return
    print(browser.evaluate(JS_RESULTS))


def detail(args, browser: fleet_browser.Browser) -> None:
    url = f"{BASE}/detail.aspx?ID={urllib.parse.quote(str(args.record_id))}"
    print(browser.read(url, JS_DETAIL, tries=15, settle=True))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.set_defaults(func=search)

    det = sub.add_parser("detail")
    det.add_argument("record_id")
    det.set_defaults(func=detail)

    args = parser.parse_args()
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("zurich-archives", profile="zurich-archives") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
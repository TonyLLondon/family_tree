#!/usr/bin/env python3
"""Gallica (BnF) — full-text search through the vault browser.

    scripts/gallica_search.py search "Stump"
    scripts/gallica_search.py ark btv1b8454695f

Plain HTTP is blocked by Cloudflare; use the home-page SRU form. See policies/automated-source-access.md § Gallica.
"""
from __future__ import annotations

import argparse
import urllib.parse

import fleet_browser

BASE = "https://gallica.bnf.fr"

JS_ACCEPT = """() => {
  const el = [...document.querySelectorAll('button, a')].find(
    e => /ok|accept|tout accepter|j.?accepte/i.test(e.innerText || '')
  );
  el?.click();
  return !!el;
}"""

JS_FILL_SEARCH = """(query) => {
  if (/blocked|Sorry, you have been blocked/i.test(document.body.innerText)) return 'BLOCKED';
  const inp = document.querySelector('input[name="motcle"], input[name="query"]');
  if (!inp) return '';
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(inp, query);
  inp.dispatchEvent(new Event('input', {bubbles: true}));
  const form = inp.closest('form');
  if (form) {
    if (form.requestSubmit) form.requestSubmit();
    else form.submit();
  } else document.querySelector('button[type=submit]')?.click();
  return 'OK';
}"""

JS_SEARCH_HITS = """() => {
  if (/blocked|Sorry, you have been blocked/i.test(document.body.innerText)) return '';
  const hits = [...document.querySelectorAll('a[href*="ark:/"], a[href*="/ark/"]')]
    .slice(0, 20)
    .map(a => a.href + '\\t' + a.innerText.replace(/\\s+/g, ' ').slice(0, 90));
  if (hits.length) return hits.join('\\n');
  return document.body.innerText.replace(/\\s+/g, ' ').trim().slice(0, 4000);
}"""

JS_SRU = """() => {
  if (/blocked|Sorry, you have been blocked/i.test(document.body.innerText)) return '';
  const t = document.body.innerText;
  if (t.includes('<record>') || t.includes('srw:')) return t.slice(0, 8000);
  return t.slice(0, 4000);
}"""

JS_ARK = """() => {
  const t = (document.querySelector('#main, main, .item-view') || document.body).innerText;
  return t.replace(/\\s+/g, ' ').trim().slice(0, 6000);
}"""


def search(args, browser: fleet_browser.Browser) -> None:
    if args.sru:
        q = urllib.parse.quote(f'gallica all "{args.query}"')
        url = (
            f"{BASE}/services/engine/search/sru?operation=searchRetrieve"
            f"&version=1.2&query={q}&maximumRecords=15"
        )
        print(browser.read(url, JS_SRU, tries=15, settle=True))
        return
    browser.resize(1440, 900)
    browser.navigate(f"{BASE}/", settle_timeout_sec=120)
    browser.wait(3)
    browser.evaluate(JS_ACCEPT)
    status = browser.evaluate(f"() => ({JS_FILL_SEARCH})({args.query!r})")
    if status == "BLOCKED":
        raise SystemExit("Gallica hard block after settle; stop and report.")
    if status != "OK":
        raise SystemExit("Gallica search field not found on home page.")
    browser.wait(8)
    for _ in range(12):
        text = browser.evaluate(JS_SEARCH_HITS)
        if text:
            print(text)
            return
        browser.wait(2)
    raise SystemExit("Gallica blocked or empty search; stop and report.")


def ark(args, browser: fleet_browser.Browser) -> None:
    ark_id = args.ark.strip()
    if not ark_id.startswith("ark:/"):
        ark_id = f"ark:/12148/{ark_id}"
    id_part = ark_id.split("/")[-1]
    url = f"{BASE}/{id_part}.fav"
    print(browser.read(url, JS_ARK, tries=12))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.add_argument("--sru", action="store_true", help="Hit the SRU endpoint directly (often blocked)")
    sea.set_defaults(func=search)

    one = sub.add_parser("ark")
    one.add_argument("ark", help="ARK fragment, e.g. btv1b8454695f")
    one.set_defaults(func=ark)

    args = parser.parse_args()
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("gallica", profile="gallica") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
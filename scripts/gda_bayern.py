#!/usr/bin/env python3
"""Bavarian State Archives finding aids (gda.bayern.de): public catalogue search.

The portal is a JavaScript form, so it is driven through a browser-fleet Chrome.
Searches run one after another in one lease, at least 10 seconds apart. No login.

    scripts/gda_bayern.py search "Knecht Wasserlos" ["Knecht Alzenau" ...] [--archive StAWü]

StAWü is the Würzburg state archive, now Staatsarchiv Kitzingen (Lower Franconia).
"""
import argparse
import json
import time

from fleet_browser import Browser

URL = "https://www.gda.bayern.de/gvl/search.xhtml"
GAP = 10
NOISE = ("Vollansicht", "Um zu prüfen", "Drucken", "Kopiere Permanentlink", "Medium:", "Sprachcode:", "Schriftcode:")

FILL = """() => {
  const no = [...document.querySelectorAll('#cookieForm input[type=submit]')].find(e => e.value === 'Ablehnen');
  if (no && no.offsetParent) no.click();
  const pick = (el, test) => { const o = [...el.options].find(test); if (o) { el.value = o.value; el.dispatchEvent(new Event('change', {bubbles: true})); return o.text; } };
  const term = document.getElementById('searchForm:searchTerm_input');
  term.focus(); term.value = %s;
  term.dispatchEvent(new Event('input', {bubbles: true})); term.dispatchEvent(new Event('change', {bubbles: true}));
  const archive = %s;
  const got = archive ? pick(document.getElementById('searchForm:searchRootDocument_input'), o => o.text.startsWith(archive)) : 'all';
  const n = document.getElementById('searchForm:valuesRecordPerpage:2'); if (n) n.click();
  return got || 'archive not found'; }"""


def search(args, browser):
    for i, query in enumerate(args.query):
        if i:
            time.sleep(GAP)
        browser.navigate(URL)
        time.sleep(3)
        chosen = browser.evaluate(FILL % (json.dumps(query), json.dumps(args.archive)))
        time.sleep(2)
        browser.evaluate("() => { document.getElementById('searchForm:searchButton').click(); return 1; }")
        time.sleep(8)
        text = browser.evaluate("() => location.href + '\\n' + document.body.innerText")
        if "Suchergebnisse" not in text:
            none = "Die Suche lieferte kein Ergebnis" in text
            print(f"##### {query} [{chosen}]\n{'No results' if none else 'UNREADABLE: ' + text[-400:]}\n", flush=True)
            continue
        found = text.split("Suchergebnisse", 1)[-1].split("Impressum\n")[0]
        lines = [x for x in found.splitlines() if x.strip() and not x.startswith(NOISE)]
        print(f"##### {query} [{chosen}]\n" + "\n".join(lines)[:args.chars] + "\n", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("search")
    one.add_argument("query", nargs="+")
    one.add_argument("--archive", default="", help="e.g. StAWü")
    one.add_argument("--chars", type=int, default=6000)
    one.set_defaults(func=search)
    args = parser.parse_args()
    with Browser("gda-bayern", profile="gda-bayern") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""LANCAT, the Lancashire Archives catalogue (archivecat.lancashire.gov.uk).

    scripts/lancat.py search "Braithwaite Loanthwaite" "Brathwaite Hawkshead 1613"
    scripts/lancat.py record ARR/4/2/2/30

Results need JavaScript, so pages are read through browser-fleet, 5 s apart
(the site's robots.txt asks for 2 s). One results page (50) per search: narrow
the words, do not page. Stops at the first refusal.
"""
import argparse
from urllib.parse import quote

import fleet_browser

BASE = "https://archivecat.lancashire.gov.uk"

JS_SEARCH = """() => {
  const t = document.body.innerText;
  const i = t.search(/Displaying \\d+ to|No results|no records/i);
  if (i < 0) return '';
  const end = t.lastIndexOf('<< First');
  const links = [...new Set([...document.querySelectorAll('a.blackLink[href^="/records/"]')]
    .map(a => a.getAttribute('href').slice(9)))];
  return t.slice(i, end > i ? end : i + 6000).replace(/\\n\\s*\\n+/g, '\\n')
    + '\\nRECORD PATHS: ' + links.join(' ; ');
}"""

JS_RECORD = """() => {
  const t = document.body.innerText;
  if (!/Reference/i.test(t)) return '';
  return t.replace(/\\n\\s*\\n+/g, '\\n').slice(0, 6000);
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["search", "record"])
    parser.add_argument("terms", nargs="+", help="search phrases, or record paths")
    args = parser.parse_args()
    with fleet_browser.Browser("lancat") as browser:
        for term in args.terms:
            print(f"\n=== {term}")
            if args.command == "search":
                url = f"{BASE}/search/all:records/0_50/all/score_desc/{quote(term)}"
                print(browser.read(url, JS_SEARCH))
            else:
                print(browser.read(f"{BASE}/records/{quote(term)}", JS_RECORD))


if __name__ == "__main__":
    main()

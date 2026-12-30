#!/usr/bin/env python3
"""Thurgau archive portal (archivportal.tg.ch): catalogue search and records.

The portal replaced query-staatsarchiv.tg.ch and checks each visitor with a
browser challenge, so pages are read through a browser-fleet Chrome. Only
/search and /records/ID are opened, which its robots.txt allows.

    scripts/thurgau.py search "Kirchenbücher Sulgen" [--page 2]
    scripts/thurgau.py record 304894
"""
import argparse
import urllib.parse

from fleet_browser import Browser

BASE = "https://archivportal.tg.ch"


def search(args, browser):
    query = urllib.parse.urlencode(
        {"page": args.page, "page_size": 25, "advanced_query": "false", "query": args.query}
    )
    print(browser.read(
        f"{BASE}/search?{query}",
        """() => { const links = [...document.querySelectorAll('a[href^="/records/"]')]
              .filter(a => /^\\/records\\/\\d+/.test(a.getAttribute('href')));
            if (!/search results/.test(document.body.innerText)) return '';
            const total = (document.body.innerText.match(/\\d+ search results/) || [''])[0];
            const seen = new Map();
            links.forEach(a => { const id = a.getAttribute('href').split('/')[2].split('?')[0]; if (!seen.has(id)) seen.set(id, a); });
            return [total, ...[...seen].map(([id, a]) => { let box = a;
              while (box.parentElement && box.parentElement.querySelectorAll('a[href^="/records/"]:not([href*="hierarchy"])').length === 1)
                box = box.parentElement;
              return id + '  ' + box.innerText.replace(/\\n:?\\n?/g, ' | ').replace(/ \\| (ORDER|VIEWER).*$/, '').slice(0, 260); })
            ].join('\\n'); }""",
    ))


def record(args, browser):
    print(browser.read(
        f"{BASE}/records/{int(args.id)}",
        """() => { const t = (document.querySelector('main') || document.body).innerText;
            return t.length > 200 && !/Verifying/.test(t) ? t.slice(0, 4000) : ''; }""",
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("search")
    one.add_argument("query")
    one.add_argument("--page", type=int, default=1)
    one.set_defaults(func=search)
    two = sub.add_parser("record")
    two.add_argument("id")
    two.set_defaults(func=record)
    args = parser.parse_args()
    with Browser("thurgau", profile="thurgau") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()

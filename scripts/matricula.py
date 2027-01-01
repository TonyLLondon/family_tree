#!/usr/bin/env python3
"""Save named register pages from Matricula (data.matricula-online.eu) through browser-fleet.

The site's robots.txt excludes Claude agents and page views. The user approved
reading named volumes with the vault browser; limits are in
policies/automated-source-access.md. One page at a time, 10 s apart across runs.

    scripts/matricula.py pages wuerzburg/alzenau/00110 160 161 -o DIR [--width 2400 --height 1800]
"""
import argparse
import os
import time

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
BASE = "https://data.matricula-online.eu/de/deutschland"


def pages(args, browser):
    os.makedirs(args.out, exist_ok=True)
    browser.resize(args.width, args.height)
    for number in args.page:
        browser.navigate(f"{BASE}/{args.volume}/?pg={number}")
        time.sleep(args.load)
        for _ in range(5):  # some pages are slow to build the viewer
            if browser.evaluate("() => document.querySelectorAll('canvas').length ? 'yes' : 'no'") == "yes":
                break
            time.sleep(4)
        state = browser.evaluate(
            """() => { const c = document.querySelector('canvas');
              const bad = document.querySelector('#imageview-loaderror.show');
              return [c ? c.width + 'x' + c.height : 'no canvas', bad ? 'LOAD ERROR' : 'ok',
                      document.title.includes('Matricula Online') ? 'Matricula' : document.title].join(' | '); }"""
        )
        if "Matricula" not in state or "no canvas" in state or "LOAD ERROR" in state:
            raise SystemExit(f"Page {number} did not open. Stop and report it: {state}")
        name = args.volume.replace("/", "-") + f"-pg{number:04d}.png"
        path = os.path.join(args.out, name)
        # The fleet tab is hidden, so the viewer draws only during a screenshot:
        # the first one wakes it, the second one shows the page.
        for _ in range(3):
            browser.screenshot(path)
            if os.path.getsize(path) > 1_000_000:
                break
            browser.evaluate("() => { window.dispatchEvent(new Event('resize')); return 1; }")
            time.sleep(3)
        if os.path.getsize(path) < 1_000_000:
            raise SystemExit(f"Page {number} came out blank: {path}")
        print(path, state, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("pages")
    one.add_argument("volume", help="diocese/parish/signature, e.g. wuerzburg/alzenau/00110")
    one.add_argument("page", type=int, nargs="+", help="viewer page number (?pg=)")
    one.add_argument("-o", "--out", required=True)
    one.add_argument("--width", type=int, default=2400)
    one.add_argument("--height", type=int, default=1800)
    one.add_argument("--load", type=float, default=7)
    one.set_defaults(func=pages)
    args = parser.parse_args()
    with Browser("matricula", profile="matricula") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()

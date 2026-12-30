#!/usr/bin/env python3
"""Save named page images from a Noorlib book through the vault browser.

Usage: .venv/bin/python scripts/noorlib.py pages BOOK_ID 149 150 -o DIR

noorlib.ir/robots.txt disallows automated agents; see the Noorlib section of
policies/automated-source-access.md before using this. Pages are opened one at a
time, 10 s apart, and the run stops on a login demand, CAPTCHA or block page.
"""
import argparse
import base64
import sys
import time
from pathlib import Path

import fleet_browser

JS_PAGE = """async () => {
  const img = [...document.images].find(i => i.src.includes('/file/book/page/') && i.naturalWidth);
  if (!img) return {error: document.body.innerText.slice(0, 600)};
  const blob = await (await fetch(img.src)).blob();
  const data = await new Promise(ok => { const r = new FileReader(); r.onload = () => ok(r.result); r.readAsDataURL(blob); });
  return {data, url: location.href};
}"""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["pages"])
    ap.add_argument("book")
    ap.add_argument("numbers", nargs="+", type=int)
    ap.add_argument("-o", "--out", required=True, type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("noorlib", profile="noorlib") as browser:
        for n in a.numbers:
            url = f"https://noorlib.ir/book/view/{a.book}?pageNumber={n}&viewType=pdf"
            browser.pace()
            fleet_browser.fleet("fleet_navigate", lease_token=browser.lease, url=url, wait_until="load")
            time.sleep(6)
            value = browser.evaluate(JS_PAGE)
            if "error" in value:
                sys.exit(f"page {n}: no page image; stopping.\n{value['error']}")
            head, data = value["data"].split(",", 1)
            path = a.out / f"printed-p{n}.{head.split('/')[1].split(';')[0]}"
            path.write_bytes(base64.b64decode(data))
            print(path)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""BBLD — Baltic biographies at bbld.de (GND person pages).

    scripts/bbld_search.py gnd 1173663347
    scripts/bbld_search.py gnd GND1173663347

TLS/curl from the research host has failed; browser-fleet only. See policies/automated-source-access.md § BBLD.
"""
from __future__ import annotations

import argparse
import re

import fleet_browser

BASES = ("https://bbld.de", "https://www.bbld.de")


def normalize_gnd(raw: str) -> str:
    digits = re.sub(r"\D", "", raw)
    if not digits:
        raise SystemExit("GND id must contain digits")
    return f"GND{digits}"


JS_PAGE = """() => {
  const t = document.body.innerText.replace(/\\s+/g, ' ').trim();
  if (/error|not found|503|502/i.test(t) && t.length < 400) return '';
  return t.slice(0, 8000);
}"""


def gnd(args, browser: fleet_browser.Browser) -> None:
    browser.resize(1440, 900)
    code = normalize_gnd(args.gnd_id)
    text = ""
    last = ""
    for base in BASES:
        url = f"{base}/{code}"
        try:
            text = browser.read(url, JS_PAGE, tries=12, settle=True)
            if text:
                break
        except SystemExit as exc:
            last = str(exc)
    if not text:
        raise SystemExit(f"BBLD unreachable or empty for {code}: {last}")
    print(text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["gnd"])
    parser.add_argument("gnd_id")
    args = parser.parse_args()
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("bbld", profile="bbld") as browser:
        gnd(args, browser)


if __name__ == "__main__":
    main()
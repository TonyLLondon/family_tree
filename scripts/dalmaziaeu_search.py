#!/usr/bin/env python3
"""Fondazione Rustia Traine — dalmaziaeu.it (Dalmatian texts and dictionary).

Plain ``curl`` gets **HTTP 403** (Cloudflare). Browser-fleet profile ``dalmaziaeu``
may reach the site from a residential network; some datacenter hosts see a hard
*Sorry, you have been blocked* page with no Turnstile to solve. Run ``check`` before
research passes.

    .venv/bin/python scripts/dalmaziaeu_search.py check
    .venv/bin/python scripts/dalmaziaeu_search.py page /raduno.aspx
    .venv/bin/python scripts/dalmaziaeu_search.py page /siccardi/siccardi%20web.pdf

For *Dalmazia Nazione* biographies, the vault already holds Garbin & de' Vidovich
(2012) via an open mirror — see sources/corpus/garbin-devidovich-2012-dalmazia-nazione/.

Policy: policies/automated-source-access.md.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
HOST = "www.dalmaziaeu.it"
BASE = f"https://{HOST}"

JS_CHECK = r"""() => {
  const t = (document.body && document.body.innerText) || '';
  const title = document.title || '';
  if (/sorry, you have been blocked|attention required/i.test(title + t)) {
    return JSON.stringify({blocked: true, hard: true, title, slice: t.slice(0, 220)});
  }
  if (/just a moment|performing security verification/i.test(t)) {
    return JSON.stringify({blocked: true, hard: false, title, slice: t.slice(0, 220)});
  }
  if (/403|forbidden/i.test(title + t)) {
    return JSON.stringify({blocked: true, hard: true, title, slice: t.slice(0, 220)});
  }
  return JSON.stringify({blocked: false, title, slice: t.slice(0, 280)});
}"""

JS_PAGE = r"""() => {
  const t = (document.body && document.body.innerText) || '';
  const title = document.title || '';
  if (/sorry, you have been blocked|attention required/i.test(title + t)) {
    return 'REFUSAL:' + t.slice(0, 400);
  }
  const links = [...document.querySelectorAll('a[href]')]
    .slice(0, 30)
    .map(a => (a.getAttribute('href') || '') + ' | ' + (a.innerText || '').trim().slice(0, 60));
  return title + '\n\n' + t.replace(/\s+/g, ' ').trim().slice(0, 6000) +
    (links.length ? '\n\nLinks:\n' + links.join('\n') : '') +
    '\nURL: ' + location.href;
}"""


def abs_url(path: str) -> str:
    p = path.strip()
    if p.startswith("http://") or p.startswith("https://"):
        return p
    if not p.startswith("/"):
        p = "/" + p
    return urljoin(BASE + "/", p.lstrip("/"))


def load_status(browser: Browser, url: str, *, wait_sec: int = 30) -> dict:
    browser.resize(1440, 900)
    browser.navigate(
        url,
        settle=True,
        settle_timeout_sec=120,
        anticf_host=HOST,
        raise_on_settle_fail=False,
    )
    for _ in range(wait_sec):
        time.sleep(1)
        raw = browser.evaluate(JS_CHECK)
        if not raw:
            continue
        data = json.loads(raw)
        if not data.get("blocked"):
            return data
        if data.get("hard"):
            return data
    data = json.loads(browser.evaluate(JS_CHECK) or "{}")
    return data or {"blocked": True, "hard": False, "title": "", "slice": "timeout"}


def cmd_check(_args: argparse.Namespace) -> None:
    with Browser("dalmaziaeu", profile="dalmaziaeu") as browser:
        data = load_status(browser, BASE + "/")
        out = {
            "ok": not data.get("blocked"),
            "blocked": data.get("blocked"),
            "hard_block": data.get("hard"),
            "title": data.get("title"),
            "note": (
                "Plain curl is 403. Hard block = no Turnstile; site may allow a "
                "residential Chrome session on profile dalmaziaeu. "
                "Dalmazia Nazione mirror: sources/corpus/garbin-devidovich-2012-dalmazia-nazione/"
            ),
        }
        print(out)


def cmd_page(args: argparse.Namespace) -> None:
    url = abs_url(args.path)
    with Browser("dalmaziaeu", profile="dalmaziaeu") as browser:
        data = load_status(browser, url)
        if data.get("blocked"):
            sys.exit(
                "Refused: dalmaziaeu.it block (hard=%s) — stop and report."
                % data.get("hard")
            )
        text = browser.evaluate(JS_PAGE)
        if text.startswith("REFUSAL:"):
            sys.exit(text)
        print(text)
        if args.output and not url.lower().endswith(".pdf"):
            Path(args.output).write_text(text, encoding="utf-8")
            print(f"Wrote text snapshot to {args.output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check").set_defaults(func=cmd_check)

    page = sub.add_parser("page", help="Fetch one site path (HTML; PDF returns guard text only)")
    page.add_argument("path", help="e.g. /raduno.aspx or /docs/")
    page.add_argument("-o", "--output", help="Optional text snapshot path")
    page.set_defaults(func=cmd_page)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
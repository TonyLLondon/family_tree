#!/usr/bin/env python3
"""Bodiam Mill local history site (www.bodiam-mill.net).

Sandhurst, Kent: 1826 Gibson survey tables, 1819 auction map, deeds, hearth tax.
Plain ``curl`` always gets an **aMember** bot check (*One moment, please…*).

Profile ``bodiam-mill`` + a CDP init script that sets non-zero ``outerWidth`` /
``outerHeight`` (fleet CDP reports ``0×0``, which fails the site's fingerprint
script). Then wait for the interstitial to auto-submit and open the page.

    .venv/bin/python scripts/bodiam_mill.py check
    .venv/bin/python scripts/bodiam_mill.py page /ProGen/Land/TM1.htm

Related (not automated here): ``kent-opc.org`` shows the same class of check to
``curl`` — one probe only; use browser when needed.

Policy: policies/browser-checks.md, policies/automated-source-access.md.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
HOST = "www.bodiam-mill.net"
BASE = f"https://{HOST}"
STAMP = Path.home() / ".cache/family_tree/bodiam_mill_last_request"
UA = "Mozilla/5.0 (compatible; family-tree-research/1.0)"

VERIFY_TITLE = "One moment, please"
VERIFY_TEXT_MARKERS = (
    "Please wait while your request is being verified",
    "being verified",
)
REFUSAL_MARKERS = (
    "access denied",
    "forbidden",
    "unauthorized",
    "rate limit",
    "too many requests",
)

BODIAM_INIT_SCRIPT = """(() => {
  const w = 1440, h = 900;
  const patch = (obj) => {
    try {
      Object.defineProperty(obj, 'outerWidth', { get: () => w, configurable: true });
      Object.defineProperty(obj, 'outerHeight', { get: () => h, configurable: true });
    } catch (e) {}
  };
  patch(window);
  try { patch(Window.prototype); } catch (e) {}
})();"""

JS_PAGE = r"""() => {
  const t = (document.body && document.body.innerText) || '';
  const title = document.title || '';
  if (/access denied|forbidden|unauthorized/i.test(title + t)) {
    return 'REFUSAL:' + t.slice(0, 400);
  }
  if (/One moment, please|being verified/i.test(title + t)) return 'BROWSER_CHECK';
  let out = title + '\n\n' + t.replace(/\s+/g, ' ').trim().slice(0, 7000);
  return out + '\nURL: ' + location.href;
}"""

JS_CHECK = r"""() => JSON.stringify({
  title: document.title,
  outer: [window.outerWidth, window.outerHeight],
  href: location.href,
  slice: ((document.body && document.body.innerText) || '').slice(0, 220)
})"""

SURVEY_PATHS = (
    "/ProGen/Land/TM1.htm",
    "/ProGen/Land/TM2.htm",
    "/ProGen/Land/Lot%207.htm",
    "/ProGen/Land/Lot%2013.htm",
    "/ProGen/Land/Lot%2014.htm",
    "/ProGen/Land/Auction%20Map.htm",
    "/ProGen/hearth_tax.htm",
    "/ProGen/deeds_intro.html",
)


def pace() -> None:
    STAMP.parent.mkdir(parents=True, exist_ok=True)
    if STAMP.exists():
        time.sleep(max(0.0, fleet_browser.PAUSE - (time.time() - STAMP.stat().st_mtime)))
    STAMP.touch()


def abs_url(path: str) -> str:
    p = path.strip()
    if p.startswith("http://") or p.startswith("https://"):
        return p
    if not p.startswith("/"):
        p = "/" + p
    return urllib.parse.urljoin(BASE + "/", p.lstrip("/"))


def curl_probe(url: str) -> dict:
    pace()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read(4000).decode("utf-8", "replace")
            return {"code": resp.status, "title": "One moment" in body, "len": len(body)}
    except urllib.error.HTTPError as err:
        return {"code": err.code, "title": False, "len": 0}


def on_verify_page(blob: str) -> bool:
    return VERIFY_TITLE in blob or any(m in blob for m in VERIFY_TEXT_MARKERS)


def hard_refusal(blob: str) -> bool:
    low = blob.lower()
    return any(m in low for m in REFUSAL_MARKERS) and "one moment" not in low


def prepare_browser(browser: Browser) -> None:
    browser.resize(1440, 900)
    browser.focus()
    browser.add_init_script(BODIAM_INIT_SCRIPT)


def wait_through_verification(browser: Browser, url: str, *, timeout_sec: float = 120) -> None:
    """Let aMember's interstitial run its JS redirect (reload every 5s on failure)."""
    deadline = time.time() + timeout_sec
    reloads_seen = 0
    while time.time() < deadline:
        browser.focus()
        time.sleep(2)
        raw = browser.evaluate(JS_CHECK) or "{}"
        try:
            state = json.loads(raw)
        except json.JSONDecodeError:
            state = {}
        blob = (state.get("title") or "") + "\n" + (state.get("slice") or "")
        if hard_refusal(blob):
            sys.exit(f"Refused: bodiam-mill.net hard block — {state.get('slice', '')[:200]}")
        if not on_verify_page(blob):
            return
        if state.get("outer") == [0, 0]:
            browser.add_init_script(BODIAM_INIT_SCRIPT)
        # Stuck on verify: occasional reload (site does this every 5s anyway)
        reloads_seen += 1
        if reloads_seen % 3 == 0:
            browser.navigate(url, settle=False, wait_until="load")
            time.sleep(2)
    sys.exit(
        "Refused: bodiam-mill.net verification not cleared after "
        f"{int(timeout_sec)}s — stop and report (rate limit or CDP outerWidth)."
    )


def load_page(browser: Browser, path: str) -> str:
    url = abs_url(path)
    browser.navigate(url, settle=False, wait_until="load")
    wait_through_verification(browser, url)
    text = browser.evaluate(JS_PAGE)
    if text == "BROWSER_CHECK":
        wait_through_verification(browser, url, timeout_sec=60)
        text = browser.evaluate(JS_PAGE)
    if isinstance(text, str) and text.startswith("REFUSAL:"):
        sys.exit(text)
    if text == "BROWSER_CHECK":
        sys.exit("Refused: bodiam-mill.net still on verification page.")
    return str(text)


def cmd_check(_args: argparse.Namespace) -> None:
    probe = curl_probe(f"{BASE}/ProGen/Land/TM1.htm")
    with Browser(
        "bodiam-mill-check",
        profile="bodiam-mill",
        acquire_extra={"cdp_background_window": False},
    ) as browser:
        prepare_browser(browser)
        url = f"{BASE}/ProGen/Land/TM1.htm"
        browser.navigate(url, settle=False)
        wait_through_verification(browser, url, timeout_sec=90)
        state = json.loads(browser.evaluate(JS_CHECK) or "{}")
        ok = not on_verify_page(
            (state.get("title") or "") + (state.get("slice") or "")
        )
        print(
            {
                "ok": ok,
                "curl_interstitial": probe.get("title", True),
                "curl_http": probe.get("code"),
                "title": state.get("title"),
                "outer": state.get("outer"),
                "profile": "bodiam-mill",
            }
        )
        if not ok:
            sys.exit(1)


def cmd_page(args: argparse.Namespace) -> None:
    with Browser(
        "bodiam-mill",
        profile="bodiam-mill",
        acquire_extra={"cdp_background_window": False},
    ) as browser:
        prepare_browser(browser)
        out = load_page(browser, args.path)
        print(out)
        if args.path.endswith("TM1.htm") and "Old Place" not in out and "Gibson" not in out:
            print(
                "\n(note: expected Gibson 1826 survey with Old Place Farm — table may use images)",
                file=sys.stderr,
            )


def cmd_batch(_args: argparse.Namespace) -> None:
    """Open the standard ProGen paths (10 s apart)."""
    with Browser(
        "bodiam-mill-batch",
        profile="bodiam-mill",
        acquire_extra={"cdp_background_window": False},
    ) as browser:
        prepare_browser(browser)
        for rel in SURVEY_PATHS:
            out = load_page(browser, rel)
            title = out.split("\n", 1)[0][:80]
            print(f"OK {rel} — {title}")
            time.sleep(max(0.0, fleet_browser.PAUSE))


def main() -> None:
    parser = argparse.ArgumentParser(description="Bodiam Mill local history (browser-fleet).")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="curl vs browser on TM1.htm")
    p = sub.add_parser("page", help="Read one path under www.bodiam-mill.net")
    p.add_argument("path", help="e.g. /ProGen/Land/TM1.htm or full URL")
    sub.add_parser("batch", help="All standard ProGen paths from the browser-check brief")
    args = parser.parse_args()
    if args.cmd == "check":
        cmd_check(args)
    elif args.cmd == "page":
        cmd_page(args)
    elif args.cmd == "batch":
        cmd_batch(args)


if __name__ == "__main__":
    main()
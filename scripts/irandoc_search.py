#!/usr/bin/env python3
"""IranDoc Ganj — Iranian theses (ganj.irandoc.ac.ir).

Connectivity from this environment is often **unreachable** (TCP timeout to
``ganj.irandoc.ac.ir``). ``robots.txt`` could not be fetched. Do not work around
blocks; run ``check`` first.

When the host answers, search uses browser-fleet profile ``irandoc`` (site may be
JS-heavy). User approved the target 30 Dec 2026 (Ahmadi thesis on East Azerbaijan
churches / Maralan context).

    .venv/bin/python scripts/irandoc_search.py check
    .venv/bin/python scripts/irandoc_search.py search "تاریخ کلیساهای استان آذربایجان شرقی"

Policy: policies/automated-source-access.md.
"""
from __future__ import annotations

import argparse
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
HOST = "ganj.irandoc.ac.ir"
BASE = f"https://{HOST}"
CONNECT_TIMEOUT = 20.0

JS_READ = r"""() => {
  const t = (document.body && document.body.innerText) || '';
  if (/captcha|robot|blocked|access denied|دسترسی/i.test(t)) return 'REFUSAL:' + t.slice(0, 400);
  if (/ورود|login|sign in/i.test(t) && t.length < 800) return 'LOGIN:' + t.slice(0, 400);
  const rows = [...document.querySelectorAll('a[href*="thesis"], a[href*="record"], .result a, tr a')]
    .slice(0, 25)
    .map(a => a.href + ' | ' + (a.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 90));
  if (rows.length) return rows.join('\n');
  return t.replace(/\s+/g, ' ').trim().slice(0, 4000) + '\nURL: ' + location.href;
}"""


def tcp_reachable() -> tuple[bool, str]:
    try:
        with socket.create_connection((HOST, 443), timeout=CONNECT_TIMEOUT):
            return True, "tcp:443 open"
    except OSError as exc:
        return False, str(exc)


def http_head() -> tuple[bool, str]:
    req = urllib.request.Request(
        BASE + "/",
        headers={"User-Agent": "family-tree-research"},
        method="HEAD",
    )
    try:
        with urllib.request.urlopen(req, timeout=CONNECT_TIMEOUT) as resp:
            return True, f"HTTP {resp.status}"
    except urllib.error.HTTPError as err:
        return True, f"HTTP {err.code}"
    except Exception as exc:
        return False, str(exc)


def refuse_unreachable() -> None:
    ok_tcp, detail_tcp = tcp_reachable()
    if not ok_tcp:
        sys.exit(
            f"Refused: cannot reach {HOST} ({detail_tcp}). "
            "IranDoc Ganj may be geo-filtered or down — stop and report."
        )


def run_search(browser: Browser, query: str) -> str:
    browser.resize(1440, 900)
    q = urllib.parse.quote(query.strip())
    for url in (
        f"{BASE}/search?q={q}",
        f"{BASE}/?",
    ):
        browser.navigate(
            url,
            settle=True,
            settle_timeout_sec=120,
            anticf_host=HOST,
            raise_on_settle_fail=False,
        )
        time.sleep(4)
        if url.endswith("/?"):
            filled = browser.evaluate(
                f"""() => {{
              const inp = document.querySelector('input[type=search], input[name=q], input[name=query], #search');
              if (!inp) return 'NO_INPUT';
              inp.value = {query!r};
              inp.dispatchEvent(new Event('input', {{bubbles: true}}));
              const btn = document.querySelector('button[type=submit], input[type=submit]');
              if (btn) btn.click(); else inp.form?.submit();
              return 'OK';
            }}"""
            )
            if filled != "OK":
                continue
            time.sleep(8)
        for _ in range(15):
            text = browser.evaluate(JS_READ)
            if text.startswith("REFUSAL:") or text.startswith("LOGIN:"):
                sys.exit(text)
            if text and len(text) > 80 and "NO_INPUT" not in text:
                return text
            time.sleep(2)
    sys.exit("IranDoc search UI not found or empty — stop and report.")


def cmd_check(_args: argparse.Namespace) -> None:
    ok_tcp, detail_tcp = tcp_reachable()
    ok_http, detail_http = (False, "skipped")
    if ok_tcp:
        ok_http, detail_http = http_head()
    print(
        {
            "host": HOST,
            "tcp": detail_tcp,
            "http": detail_http,
            "reachable": ok_tcp and ok_http,
            "note": "If reachable=false, do not retry in a loop — report unreachable.",
        }
    )
    if not ok_tcp:
        sys.exit(2)


def cmd_search(args: argparse.Namespace) -> None:
    if not args.query.strip():
        sys.exit("Need a search query.")
    refuse_unreachable()
    with Browser("irandoc", profile="irandoc") as browser:
        print(run_search(browser, args.query))


def cmd_record(args: argparse.Namespace) -> None:
    refuse_unreachable()
    path = args.record_id.strip()
    if path.startswith("http"):
        url = path
    else:
        url = f"{BASE}/{path.lstrip('/')}"
    with Browser("irandoc", profile="irandoc") as browser:
        browser.navigate(url, settle=True, settle_timeout_sec=90, anticf_host=HOST, raise_on_settle_fail=False)
        time.sleep(4)
        text = browser.evaluate(JS_READ)
        if text.startswith("REFUSAL:") or text.startswith("LOGIN:"):
            sys.exit(text)
        print(text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check", help="TCP/HTTP reachability (no browser)").set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="Thesis search when host is reachable")
    sea.add_argument("query")
    sea.set_defaults(func=cmd_search)

    rec = sub.add_parser("record", help="Open a record URL or path")
    rec.add_argument("record_id")
    rec.set_defaults(func=cmd_record)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
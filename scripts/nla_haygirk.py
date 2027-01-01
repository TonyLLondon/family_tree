#!/usr/bin/env python3
"""National Library of Armenia — Հայ Գիրք Koha OPAC (haygirk.nla.am).

Armenian book database with many **upload/** PDF scans. Plain ``curl`` gets
**403** (Cloudflare); profile ``nla-haygirk`` + ``fleet_challenges.settle_page``
on each navigation. PDF download uses the browser session after ``record``.

    .venv/bin/python scripts/nla_haygirk.py check
    .venv/bin/python scripts/nla_haygirk.py search Երիցեանց
    .venv/bin/python scripts/nla_haygirk.py search "կաթողիկոսութիւնը" --idx title
    .venv/bin/python scripts/nla_haygirk.py record 45645
    .venv/bin/python scripts/nla_haygirk.py pdf https://haygirk.nla.am/upload/.../amenayn_hayotsa_1894.pdf -o out.pdf

Browser-check polling uses ``fleet_browser_retry`` (90s cap; settle + one **fresh tab** retry).

Policy: policies/automated-source-access.md, policies/browser-checks.md.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import fleet_browser
import pdf_browser_fetch
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
HOST = "haygirk.nla.am"
BASE = f"https://{HOST}"
UA = "Mozilla/5.0 (compatible; family-tree-research/1.0)"
STAMP = Path.home() / ".cache/family_tree/nla_haygirk_last_request"

JS_SEARCH = r"""() => {
  const t = document.body.innerText || '';
  if (/Just a moment|Performing security verification/i.test(t)) return 'BROWSER_CHECK';
  const lines = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a[href*="opac-detail.pl"]')) {
    const h = a.href || '';
    const m = h.match(/biblionumber=(\d+)/);
    if (!m || seen.has(m[1])) continue;
    const title = (a.innerText || '').replace(/\s+/g, ' ').trim();
    if (title.length < 4) continue;
    seen.add(m[1]);
    lines.push(m[1] + ' | ' + title.slice(0, 120) + ' | ' + h.split('&query')[0]);
    if (lines.length >= 25) break;
  }
  const n = (t.match(/(\d+)\s+results?/i) || [])[0] || 'Results';
  if (!lines.length) return n + '\n\n(no opac-detail rows parsed)\nURL: ' + location.href;
  return n + '\n\n' + lines.join('\n') + '\nURL: ' + location.href;
}"""

JS_RECORD = r"""() => {
  const t = document.body.innerText || '';
  if (/Just a moment|Performing security verification/i.test(t)) return 'BROWSER_CHECK';
  const pdfs = [...document.querySelectorAll('a[href]')]
    .map(a => a.href).filter(h => /\/upload\/.*\.pdf/i.test(h));
  const uniq = [...new Set(pdfs)];
  let out = (document.title || '') + '\n\n' + t.replace(/\s+/g, ' ').trim().slice(0, 5500);
  if (uniq.length) out += '\n\nPDFs:\n' + uniq.join('\n');
  const viewers = [...document.querySelectorAll('a[href*="opac-imageviewer"]')]
    .map(a => a.href).filter((v, i, arr) => arr.indexOf(v) === i);
  if (viewers.length) out += '\n\nImage viewer:\n' + viewers.join('\n');
  return out + '\nURL: ' + location.href;
}"""



def pace() -> None:
    STAMP.parent.mkdir(parents=True, exist_ok=True)
    if STAMP.exists():
        time.sleep(max(0.0, fleet_browser.PAUSE - (time.time() - STAMP.stat().st_mtime)))
    STAMP.touch()


def retry_after_browser_check(browser: Browser, url: str) -> None:
    from fleet_browser_retry import retry_after_browser_check as _retry

    _retry(
        browser,
        url,
        anticf_host=HOST,
        site_markers=("Just a moment", "Performing security verification"),
        refuse_message="Refused: haygirk.nla.am browser check not cleared — stop and report.",
    )


def navigate(browser: Browser, url: str) -> None:
    browser.resize(1440, 900)
    browser.navigate(
        url,
        settle=True,
        settle_timeout_sec=120,
        anticf_host=HOST,
        raise_on_settle_fail=False,
    )
    time.sleep(2)
    retry_after_browser_check(browser, url)


def read_js(browser: Browser, url: str, js: str, *, wait: int = 12) -> str:
    from fleet_browser_retry import poll_evaluate

    navigate(browser, url)

    def ready(text) -> bool:
        if not isinstance(text, str):
            return False
        if len(text) > 60 and "(no opac-detail rows parsed)" not in text:
            return True
        return " | " in text

    return poll_evaluate(
        browser,
        url,
        js,
        anticf_host=HOST,
        site_markers=("Just a moment", "Performing security verification"),
        refuse_message="Refused: browser check on haygirk — stop and report.",
        max_wait_sec=float(max(wait, 90)),
        ready=ready,
    )


def search_url(query: str, *, idx: str = "") -> str:
    params: dict[str, str] = {"q": query.strip()}
    if idx.strip():
        params["idx"] = idx.strip()
    return f"{BASE}/cgi-bin/koha/opac-search.pl?" + urllib.parse.urlencode(params)


def record_url(biblionumber: str) -> str:
    return f"{BASE}/cgi-bin/koha/opac-detail.pl?biblionumber={urllib.parse.quote(biblionumber.strip())}"


def cmd_check(_args: argparse.Namespace) -> None:
    with Browser("nla-haygirk", profile="nla-haygirk") as browser:
        navigate(browser, f"{BASE}/")
        title = browser.evaluate("() => document.title || ''")
        ok = "Koha" in title and "Just a moment" not in title
    print({"ok": ok, "title": title, "profile": "nla-haygirk"})


def cmd_search(args: argparse.Namespace) -> None:
    pace()
    if not args.query.strip():
        sys.exit("Need a search query.")
    url = search_url(args.query, idx=args.idx or "")
    with Browser("nla-haygirk", profile="nla-haygirk") as browser:
        print(read_js(browser, url, JS_SEARCH))


def cmd_record(args: argparse.Namespace) -> None:
    pace()
    url = record_url(args.biblionumber)
    with Browser("nla-haygirk", profile="nla-haygirk") as browser:
        print(read_js(browser, url, JS_RECORD))


def cmd_pdf(args: argparse.Namespace) -> None:
    pace()
    pdf_url = args.url.strip()
    if not pdf_url.startswith("http"):
        pdf_url = f"{BASE}/{pdf_url.lstrip('/')}"
    out = Path(args.output)
    with Browser("nla-haygirk", profile="nla-haygirk") as browser:
        navigate(browser, f"{BASE}/")
        data = pdf_browser_fetch.fetch_pdf_bytes(browser, pdf_url)
    if not data.startswith(b"%PDF"):
        sys.exit("Refused or not a PDF — stop and report.")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"Wrote {len(data)} bytes to {out}\n{pdf_url}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check").set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="OPAC search (one page per run)")
    sea.add_argument("query")
    sea.add_argument("--idx", default="", help="Koha index: title, author, …")
    sea.set_defaults(func=cmd_search)

    rec = sub.add_parser("record", help="opac-detail.pl by biblionumber")
    rec.add_argument("biblionumber")
    rec.set_defaults(func=cmd_record)

    pdf = sub.add_parser("pdf", help="Download upload/*.pdf via browser session")
    pdf.add_argument("url", help="Full https://haygirk.nla.am/upload/...pdf URL")
    pdf.add_argument("-o", "--output", required=True)
    pdf.set_defaults(func=cmd_pdf)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""National Library of Armenia periodicals — Հայ մամուլ (tert.nla.am).

Sister Koha OPAC to haygirk.nla.am; many issues link to **/archive/** scan folders and
PDFs. Plain ``curl`` returns Cloudflare **403**; reuse profile ``nla-haygirk`` and the
same settle + ``fleet_browser_retry`` path as ``nla_haygirk.py``.

    .venv/bin/python scripts/nla_tert.py check
    .venv/bin/python scripts/nla_tert.py search "Րաֆֆի տարեգիրք"
    .venv/bin/python scripts/nla_tert.py record BIBLIONUMBER
    .venv/bin/python scripts/nla_tert.py archive https://tert.nla.am/archive/SOME/path/
    .venv/bin/python scripts/nla_tert.py pdf https://tert.nla.am/archive/.../file.pdf -o out.pdf

Policy: policies/automated-source-access.md, policies/browser-checks.md.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.parse
from pathlib import Path

import fleet_browser
import pdf_browser_fetch
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
HOST = "tert.nla.am"
BASE = f"https://{HOST}"
STAMP = Path.home() / ".cache/family_tree/nla_tert_last_request"
PROFILE = "nla-haygirk"
CF_MARKERS = ("Just a moment", "Performing security verification")
REFUSE = "Refused: tert.nla.am browser check not cleared — stop and report."

JS_SEARCH = r"""() => {
  const t = document.body.innerText || '';
  if (/Just a moment|Performing security verification/i.test(t)) return 'BROWSER_CHECK';
  const lines = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a[href*="opac-detail"], a[href*="opac-serialissues"]')) {
    const h = a.href || '';
    const m = h.match(/biblionumber=(\d+)/);
    const title = (a.innerText || '').replace(/\s+/g, ' ').trim();
    if (!m || seen.has(m[1]) || title.length < 3) continue;
    seen.add(m[1]);
    lines.push(m[1] + ' | ' + title.slice(0, 120) + ' | ' + h.split('&query')[0]);
    if (lines.length >= 30) break;
  }
  const n = (t.match(/(\d+)\s+results?/i) || [])[0] || 'Search';
  if (!lines.length) return n + '\n\n(no opac rows)\nURL: ' + location.href;
  return n + '\n\n' + lines.join('\n') + '\nURL: ' + location.href;
}"""

JS_RECORD = r"""() => {
  const t = document.body.innerText || '';
  if (/Just a moment|Performing security verification/i.test(t)) return 'BROWSER_CHECK';
  const pdfs = [...document.querySelectorAll('a[href]')]
    .map((a) => a.href).filter((h) => /\.pdf(\?|$)/i.test(h));
  const archives = [...document.querySelectorAll('a[href*="/archive/"]')]
    .map((a) => a.href).filter((v, i, arr) => arr.indexOf(v) === i);
  let out = (document.title || '') + '\n\n' + t.replace(/\s+/g, ' ').trim().slice(0, 6000);
  if (archives.length) out += '\n\nArchive links:\n' + archives.join('\n');
  if (pdfs.length) out += '\n\nPDFs:\n' + pdfs.join('\n');
  return out + '\nURL: ' + location.href;
}"""

JS_ARCHIVE = r"""() => {
  const t = document.body.innerText || '';
  if (/Just a moment|Performing security verification/i.test(t)) return 'BROWSER_CHECK';
  const rows = [];
  for (const a of document.querySelectorAll('a[href]')) {
    const h = a.href || '';
    const label = (a.innerText || '').replace(/\s+/g, ' ').trim();
    if (/\.pdf(\?|$)/i.test(h) || (/\/archive\//i.test(h) && label)) {
      rows.push(h + '\t' + label.slice(0, 100));
    }
    if (rows.length >= 40) break;
  }
  return (document.title || '') + '\n\n' + (rows.join('\n') || t.slice(0, 4000)) + '\nURL: ' + location.href;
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
        site_markers=CF_MARKERS,
        refuse_message=REFUSE,
    )


def navigate(browser: Browser, url: str) -> None:
    browser.resize(1440, 900)
    browser.navigate(
        url,
        settle=True,
        settle_timeout_sec=90,
        anticf_host=HOST,
        raise_on_settle_fail=False,
    )
    time.sleep(2)
    retry_after_browser_check(browser, url)


def read_js(browser: Browser, url: str, js: str, *, max_wait_sec: float = 90) -> str:
    from fleet_browser_retry import poll_evaluate

    navigate(browser, url)

    def ready(text) -> bool:
        if not isinstance(text, str) or text == "BROWSER_CHECK":
            return False
        if "(no opac rows)" in text:
            return True
        return bool(
            re.search(r"No results found", text, re.I)
            or re.search(r"\d+\s+results?", text, re.I)
            or " | " in text
        )

    return poll_evaluate(
        browser,
        url,
        js,
        anticf_host=HOST,
        site_markers=CF_MARKERS,
        refuse_message=REFUSE,
        max_wait_sec=max_wait_sec,
        ready=ready,
    )


def search_url(query: str, *, idx: str = "") -> str:
    params: dict[str, str] = {"q": query.strip()}
    if idx.strip():
        params["idx"] = idx.strip()
    return f"{BASE}/cgi-bin/koha/opac-search.pl?" + urllib.parse.urlencode(params)


def record_url(biblionumber: str) -> str:
    return (
        f"{BASE}/cgi-bin/koha/opac-detail.pl?"
        + urllib.parse.urlencode({"biblionumber": biblionumber.strip()})
    )


def cmd_check(_args: argparse.Namespace) -> None:
    url = f"{BASE}/"
    with Browser("nla-tert", profile=PROFILE) as browser:
        navigate(browser, url)
        title = browser.evaluate("() => document.title || ''")
        ok = "մամուլ" in title or "mamul" in title.lower()
        if "Just a moment" in title:
            ok = False
    print({"ok": ok, "title": title, "profile": PROFILE})


def cmd_search(args: argparse.Namespace) -> None:
    pace()
    if not args.query.strip():
        sys.exit("Need a search query.")
    url = search_url(args.query, idx=args.idx or "")
    with Browser("nla-tert", profile=PROFILE) as browser:
        print(read_js(browser, url, JS_SEARCH))


def cmd_record(args: argparse.Namespace) -> None:
    pace()
    url = record_url(args.biblionumber)
    with Browser("nla-tert", profile=PROFILE) as browser:
        print(read_js(browser, url, JS_RECORD, max_wait_sec=120))


def cmd_archive(args: argparse.Namespace) -> None:
    pace()
    raw = args.path_or_url.strip()
    url = raw if raw.startswith("http") else f"{BASE}/{raw.lstrip('/')}"
    with Browser("nla-tert", profile=PROFILE) as browser:
        print(read_js(browser, url, JS_ARCHIVE, max_wait_sec=120))


def cmd_pdf(args: argparse.Namespace) -> None:
    pace()
    pdf_url = args.url.strip()
    if not pdf_url.startswith("http"):
        pdf_url = f"{BASE}/{pdf_url.lstrip('/')}"
    out = Path(args.output)
    with Browser("nla-tert", profile=PROFILE) as browser:
        navigate(browser, f"{BASE}/")
        data = pdf_browser_fetch.fetch_pdf_bytes(browser, pdf_url)
    if not data.startswith(b"%PDF"):
        sys.exit("Refused or not a PDF — stop and report.")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"Wrote {len(data)} bytes to {out}\n{pdf_url}")


def main() -> None:
    parser = argparse.ArgumentParser(description="NLA Armenian periodicals OPAC (tert.nla.am).")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check").set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="OPAC search")
    sea.add_argument("query")
    sea.add_argument("--idx", default="", help="Koha index: title, author, …")
    sea.set_defaults(func=cmd_search)

    rec = sub.add_parser("record", help="Serial / issue record by biblionumber")
    rec.add_argument("biblionumber")
    rec.set_defaults(func=cmd_record)

    arc = sub.add_parser("archive", help="List PDFs / subfolders under /archive/…")
    arc.add_argument("path_or_url")
    arc.set_defaults(func=cmd_archive)

    pdf = sub.add_parser("pdf", help="Download one PDF via browser session (chunked)")
    pdf.add_argument("url")
    pdf.add_argument("-o", "--output", required=True)
    pdf.set_defaults(func=cmd_pdf)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
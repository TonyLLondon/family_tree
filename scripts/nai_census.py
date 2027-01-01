#!/usr/bin/env python3
"""National Archives of Ireland — 1901 and 1911 census (nationalarchives.ie).

Free index and household forms; no login. ``robots.txt`` allows all agents (31 Dec 2026).
Search and record pages use **URL hash** parameters and need browser-fleet profile
``nai-census`` (~12 s for results). **Between two searches** the script loads the site
home page so the SPA re-reads the hash. Census form PDFs download with paced ``curl``.

    .venv/bin/python scripts/nai_census.py check
    .venv/bin/python scripts/nai_census.py search --year 1901 --surname Leary \\
        --county Cork --townland Coolmountain
    .venv/bin/python scripts/nai_census.py record 5932721 --year 1901
    .venv/bin/python scripts/nai_census.py image nai000569335 -o manual/census-page.pdf

Policy: policies/automated-source-access.md. Named people with a place only.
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
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
HOST = "nationalarchives.ie"
BASE = f"https://{HOST}"
HOME = f"{BASE}/"
SEARCH_PATH = "/collections/search-the-census/search-results/"
RECORD_PATH = "/collections/search-the-census/census-record/"
IMAGE_PATH = "/collections/search-the-census/view-pdf/"
UA = "Mozilla/5.0 (compatible; family-tree-research/1.0)"
STAMP = Path.home() / ".cache/family_tree/nai_census_last_request"
SEARCH_WAIT_SEC = 12

JS_ACCEPT = r"""() => {
  const btn = [...document.querySelectorAll('button')].find(
    b => /accept/i.test((b.innerText || '') + (b.getAttribute('aria-label') || ''))
  );
  if (btn) btn.click();
  return !!btn;
}"""

JS_SEARCH = r"""() => {
  const t = (document.body && document.body.innerText) || '';
  if (/access denied|429|too many requests/i.test(t)) return 'REFUSAL:' + t.slice(0, 300);
  const rows = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a[href*="census-record"][href*="id="]')) {
    const h = a.href || '';
    const m = h.match(/[?&#]id=(\d+)/);
    if (!m || seen.has(m[1])) continue;
  const card = a.closest('tr, li, article, [class*="result"]') || a.parentElement;
    const block = (card && card.innerText) || a.innerText || '';
    if (block.replace(/\s+/g, ' ').trim().length < 8) continue;
    seen.add(m[1]);
    rows.push(m[1] + ' | ' + block.replace(/\s+/g, ' ').trim().slice(0, 140) + ' | ' + h.split('#')[0] + '#id=' + m[1]);
    if (rows.length >= 30) break;
  }
  let header = 'Search results';
  const n = t.match(/(\d+)\s+results?/i);
  if (n) header = n[0];
  if (!rows.length) return header + '\n\n(no census-record links parsed yet)\nURL: ' + location.href;
  return header + '\n\n' + rows.join('\n') + '\nURL: ' + location.href;
}"""

JS_RECORD = r"""() => {
  const t = (document.body && document.body.innerText) || '';
  if (/access denied|429|too many requests/i.test(t)) return 'REFUSAL:' + t.slice(0, 300);
  const pdfs = [...document.querySelectorAll('a[href*="view-pdf"]')]
    .map(a => a.href).filter((v, i, arr) => arr.indexOf(v) === i);
  const people = [...document.querySelectorAll('a[href*="census-record"][href*="id="]')]
    .map(a => (a.innerText || '').replace(/\s+/g, ' ').trim()).filter(x => x.length > 2)
    .filter((v, i, arr) => arr.indexOf(v) === i).slice(0, 20);
  let out = (document.title || '') + '\n\n' + t.replace(/\s+/g, ' ').trim().slice(0, 5500);
  if (people.length) out += '\n\nHousehold links:\n' + people.join('\n');
  if (pdfs.length) out += '\n\nForm images:\n' + pdfs.join('\n');
  return out + '\nURL: ' + location.href;
}"""


def pace() -> None:
    STAMP.parent.mkdir(parents=True, exist_ok=True)
    if STAMP.exists():
        time.sleep(max(0.0, fleet_browser.PAUSE - (time.time() - STAMP.stat().st_mtime)))
    STAMP.touch()


def hash_fragment(params: dict[str, str]) -> str:
    return "#" + urllib.parse.urlencode({k: v for k, v in params.items() if v != ""})


def run_browser(browser: Browser, url: str, js: str, *, wait_sec: int = SEARCH_WAIT_SEC) -> str:
    browser.resize(1440, 900)
    browser.navigate(url, settle=True, settle_timeout_sec=120, raise_on_settle_fail=False)
    time.sleep(2)
    browser.evaluate(JS_ACCEPT)
    last = ""
    for _ in range(wait_sec + 20):
        time.sleep(1)
        text = browser.evaluate(js)
        if not isinstance(text, str):
            continue
        last = text
        if text.startswith("REFUSAL:"):
            sys.exit(text)
        if "no census-record links parsed yet" in text:
            continue
        if " | " in text or "Form images:" in text:
            return text
        if js == JS_RECORD and len(text) > 1200:
            return text
    if last.startswith("REFUSAL:"):
        sys.exit(last)
    if not last:
        sys.exit("Empty census page — stop and report.")
    return last


def prep_fresh_search(browser: Browser) -> None:
    """Load a neutral page so the next search hash is applied cleanly."""
    browser.navigate(HOME, settle=True, settle_timeout_sec=60, raise_on_settle_fail=False)
    time.sleep(2)
    browser.evaluate(JS_ACCEPT)


def cmd_check(_args: argparse.Namespace) -> None:
    pace()
    req = urllib.request.Request(
        f"{BASE}{IMAGE_PATH}?doc=nai000569335",
        headers={"User-Agent": UA},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            head = resp.read(8)
    except urllib.error.HTTPError as err:
        sys.exit(f"Refused: HTTP {err.code} on census PDF — stop and report.")
    ok_pdf = head.startswith(b"%PDF")
    with Browser("nai-census", profile="nai-census") as browser:
        prep_fresh_search(browser)
        url = BASE + SEARCH_PATH + hash_fragment(
            {
                "census_year": "1901",
                "surname__icontains": "Leary",
                "county": "Cork",
                "townland__icontains": "Coolmountain",
                "limit": "5",
            }
        )
        text = run_browser(browser, url, JS_SEARCH)
        ok_search = "5932721" in text or "Leary" in text
    print(
        {
            "ok": ok_pdf and ok_search,
            "pdf_curl": ok_pdf,
            "search_sample": ok_search,
            "profile": "nai-census",
        }
    )


def cmd_search(args: argparse.Namespace) -> None:
    pace()
    if not args.surname.strip():
        sys.exit("Need --surname.")
    if not args.county and not args.townland and not args.ded:
        sys.exit("Need at least one place filter: --county, --townland, or --ded.")
    year = str(args.year)
    params: dict[str, str] = {
        "census_year": year,
        "surname__icontains": args.surname.strip(),
        "limit": str(args.limit or 30),
    }
    if args.firstname:
        params["firstname__icontains"] = args.firstname.strip()
    if args.county:
        params["county"] = args.county.strip()
    if args.townland:
        params["townland__icontains"] = args.townland.strip()
    if args.ded:
        params["ded__icontains"] = args.ded.strip()
    url = BASE + SEARCH_PATH + hash_fragment(params)
    with Browser("nai-census", profile="nai-census") as browser:
        prep_fresh_search(browser)
        print(run_browser(browser, url, JS_SEARCH))


def cmd_record(args: argparse.Namespace) -> None:
    pace()
    rid = args.record_id.strip()
    year = str(args.year)
    url = BASE + RECORD_PATH + hash_fragment({"id": rid, "c20_year": year})
    with Browser("nai-census", profile="nai-census") as browser:
        print(run_browser(browser, url, JS_RECORD, wait_sec=14))


def cmd_image(args: argparse.Namespace) -> None:
    doc = args.doc.strip()
    if "doc=" in doc:
        m = re.search(r"doc=([A-Za-z0-9]+)", doc)
        doc_id = m.group(1) if m else doc
        url = doc if doc.startswith("http") else BASE + doc
    else:
        doc_id = doc
        url = f"{BASE}{IMAGE_PATH}?doc={urllib.parse.quote(doc_id)}"
    pace()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = resp.read()
    except urllib.error.HTTPError as err:
        sys.exit(f"Refused: HTTP {err.code} — stop and report.")
    except urllib.error.URLError as err:
        sys.exit(f"Refused: {err.reason}")
    if not data.startswith(b"%PDF"):
        sys.exit("Refused or not a PDF — stop and report.")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"Wrote {len(data)} bytes to {out}\n{url}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check").set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="Hash search (one page per run)")
    sea.add_argument("--year", type=int, choices=(1901, 1911), required=True)
    sea.add_argument("--surname", required=True)
    sea.add_argument("--firstname", help="firstname__icontains")
    sea.add_argument("--county", help="County name, e.g. Cork")
    sea.add_argument("--townland", help="townland__icontains")
    sea.add_argument("--ded", help="District Electoral Division (ded__icontains)")
    sea.add_argument("--limit", type=int, default=30)
    sea.set_defaults(func=cmd_search)

    rec = sub.add_parser("record", help="Household census-record page")
    rec.add_argument("record_id", help="Numeric id from search (e.g. 5932721)")
    rec.add_argument("--year", type=int, choices=(1901, 1911), required=True)
    rec.set_defaults(func=cmd_record)

    img = sub.add_parser("image", help="Download one census form PDF (curl)")
    img.add_argument("doc", help="doc id (e.g. nai000569335) or full view-pdf URL")
    img.add_argument("-o", "--output", required=True)
    img.set_defaults(func=cmd_image)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
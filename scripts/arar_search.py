#!/usr/bin/env python3
"""ARAR / Pan-Armenian Digital Library (arar.sci.am, dLibra).

Armenian journals, books and PDFs. ``robots.txt`` disallows ``/dlibra/results`` and
related search paths; user approved scripted search 30 Dec 2026 (Saginian / Tabriz
research). Under load the site may show a short browser check — profile ``arar`` uses
``fleet_browser`` settle.

    .venv/bin/python scripts/arar_search.py check
    .venv/bin/python scripts/arar_search.py search "ՅԱՀՅԱՄԱՍԻՀԻ"
    .venv/bin/python scripts/arar_search.py search Սագինեան --page 0
    .venv/bin/python scripts/arar_search.py record 325324
    .venv/bin/python scripts/arar_search.py pdf 325324 355-375.pdf -o manual/355-375.pdf

Direct ``/Content/<id>/<file>.pdf`` URLs are not listed under ``Disallow: /Content/*/download``.
Browser-check polling uses ``fleet_browser_retry`` (90s cap; settle + one **fresh tab** retry).

Policy: policies/automated-source-access.md. Finding aid + cited PDFs only.
"""
from __future__ import annotations

import argparse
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
HOST = "arar.sci.am"
BASE = f"https://{HOST}"
UA = "Mozilla/5.0 (compatible; family-tree-research/1.0)"
STAMP = Path.home() / ".cache/family_tree/arar_last_request"

JS_READ_RESULTS = r"""() => {
  const t = document.body.innerText || '';
  if (/High Load|Verifying Browser/i.test(t)) return 'BROWSER_CHECK';
  if (/Session expired|Error 409/i.test(t)) return 'REFUSAL: session expired — retry check';
  const m = t.match(/Number of results:\s*(\d+)/i);
  let out = m ? 'Number of results: ' + m[1] : 'Search results';
  const links = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a[href*="/edition/"]')) {
    const h = (a.href || '').split('?')[0];
    if (!/\/publication\/\d+\/edition\/\d+$/i.test(h)) continue;
    const y = a.getBoundingClientRect().y;
    if (y < 150) continue;
    const id = (h.match(/\/edition\/(\d+)$/) || [])[1];
    if (!id || seen.has(id)) continue;
    const title = (a.innerText || '').replace(/\s+/g, ' ').trim();
    if (title.length < 3) continue;
    seen.add(id);
    links.push(id + ' | ' + title.slice(0, 120) + ' | ' + h);
    if (links.length >= 25) break;
  }
  if (links.length) out += '\n\n' + links.join('\n');
  else if (/No results/i.test(t)) out += '\n\n(no hits on this page)';
  else out += '\n\n' + t.slice(0, 2500);
  return out + '\nURL: ' + location.href;
}"""


JS_CONTENT_PDFS = r"""() => {
  const found = [];
  const scan = (s) => {
    if (!s) return;
    for (const m of s.matchAll(/https?:\/\/arar\.sci\.am\/Content\/\d+\/[^"'<>\s]+\.pdf/gi)) {
      found.push(decodeURIComponent(m[0]));
    }
    for (const m of s.matchAll(/\/Content\/\d+\/[^"'<>\s]+\.pdf/gi)) {
      found.push(decodeURIComponent(location.origin + m[0]));
    }
  };
  for (const a of document.querySelectorAll('a[href*="/Content/"]')) {
    const h = a.getAttribute('href') || '';
    if (/\.pdf/i.test(h)) scan(h.startsWith('http') ? h : location.origin + h);
  }
  for (const el of document.querySelectorAll('iframe, embed, object')) {
    scan(el.src || '');
    scan(el.getAttribute('data') || '');
  }
  scan(document.documentElement.innerHTML);
  return [...new Set(found)].slice(0, 15);
}"""

JS_RECORD_TEXT = r"""() => {
  const t = document.body.innerText || '';
  if (/High Load|Verifying Browser/i.test(t)) return 'BROWSER_CHECK';
  const root = document.querySelector('main, #content, .docmetadata') || document.body;
  return root.innerText.replace(/\s+/g, ' ').trim().slice(0, 6000);
}"""


def pace() -> None:
    STAMP.parent.mkdir(parents=True, exist_ok=True)
    if STAMP.exists():
        time.sleep(max(0.0, fleet_browser.PAUSE - (time.time() - STAMP.stat().st_mtime)))
    STAMP.touch()


def retry_after_browser_check(browser: Browser, url: str) -> None:
    """Re-settle and reload when ARAR or Cloudflare shows a browser check."""
    from fleet_browser_retry import retry_after_browser_check as _retry

    _retry(
        browser,
        url,
        anticf_host=HOST,
        site_markers=("High Load", "Verifying Browser", "Verifying your browser"),
        refuse_message="Refused: ARAR browser check not cleared after settle — stop and report.",
    )


def results_url(query: str, page: int = 0) -> str:
    q = urllib.parse.quote(query.strip())
    return f"{BASE}/dlibra/results?q={q}&action=SimpleSearchAction&type=-6&p={max(0, page)}"


def http_get(url: str, *, binary: bool = False) -> bytes | str:
    pace()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = resp.read()
    except urllib.error.HTTPError as err:
        sys.exit(f"HTTP {err.code} for {url} — stop and report.")
    except urllib.error.URLError as err:
        sys.exit(f"Refused: {err.reason} for {url}")
    if binary:
        return data
    raw = data.decode("utf-8", "replace")
    if "High Load" in raw and "Verifying Browser" in raw:
        sys.exit("Refused: ARAR browser verification (use profile arar / retry).")
    return raw


def run_search(browser: Browser, query: str, page: int) -> str:
    browser.resize(1440, 900)
    url = results_url(query, page)
    browser.navigate(
        url,
        settle=True,
        settle_timeout_sec=120,
        anticf_host=HOST,
        raise_on_settle_fail=False,
    )
    retry_after_browser_check(browser, url)
    from fleet_browser_retry import poll_evaluate

    def ready(text) -> bool:
        if not isinstance(text, str) or text.startswith("REFUSAL:"):
            return False
        return "Number of results" in text or "/edition/" in text or "no hits" in text.lower()

    return poll_evaluate(
        browser,
        url,
        JS_READ_RESULTS,
        anticf_host=HOST,
        site_markers=("High Load", "Verifying Browser", "Verifying your browser"),
        refuse_message="Refused: ARAR search page not ready — stop and report.",
        ready=ready,
    )


def normalize_content_filename(filename: str) -> str:
    """Basename for ARAR Content URLs; record lines often use ``+`` for spaces."""
    name = filename.strip()
    if name.startswith("http://") or name.startswith("https://"):
        name = urllib.parse.urlparse(name).path.rsplit("/", 1)[-1]
    name = urllib.parse.unquote(name)
    if "+" in name:
        name = name.replace("+", " ")
    if not name.lower().endswith(".pdf"):
        name += ".pdf"
    return name


def content_pdf_url(doc_id: str, filename: str) -> str:
    fid = doc_id.strip()
    name = normalize_content_filename(filename)
    enc_name = urllib.parse.quote(name, safe="")
    return f"{BASE}/Content/{urllib.parse.quote(fid, safe='')}/{enc_name}"


def http_download_pdf(url: str, out: Path, *, timeout_sec: float = 900) -> bool:
    """Stream a Content PDF to disk. Returns False if response is not a PDF."""
    pace()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            first = b""
            with out.open("wb") as handle:
                while True:
                    chunk = resp.read(1024 * 1024)
                    if not chunk:
                        break
                    if len(first) < 8:
                        first += chunk
                        first = first[:8]
                    handle.write(chunk)
    except urllib.error.HTTPError as err:
        sys.exit(f"HTTP {err.code} for {url} — stop and report.")
    except urllib.error.URLError as err:
        sys.exit(f"Refused: {err.reason} for {url}")
    with out.open("rb") as handle:
        return handle.read(5) == b"%PDF"


def js_content_url_for_edition(edition_id: str) -> str:
    eid = edition_id.strip().replace("\\", "\\\\").replace("'", "\\'")
    return f"""() => {{
  const want = '{eid}';
  const pat = new RegExp('/edition/' + want + '(/content)?/?$');
  for (const a of document.querySelectorAll('a[href*="/edition/"]')) {{
    const h = a.getAttribute('href') || '';
    if (!pat.test(h.split('?')[0])) continue;
    const base = h.startsWith('http') ? h.split('?')[0] : (location.origin + h.split('?')[0]);
    if (base.endsWith('/content')) return base;
    return base.replace(/\\/$/, '') + '/content';
  }}
  return '';
}}"""


def run_record(browser: Browser, doc_id: str) -> str:
    eid = doc_id.strip()
    url = f"{BASE}/dlibra/docmetadata?id={urllib.parse.quote(eid)}&from=publication"
    browser.navigate(url, settle=True, settle_timeout_sec=90, anticf_host=HOST, raise_on_settle_fail=False)
    time.sleep(2)
    retry_after_browser_check(browser, url)
    from fleet_browser_retry import poll_evaluate

    text = poll_evaluate(
        browser,
        url,
        JS_RECORD_TEXT,
        anticf_host=HOST,
        site_markers=("High Load", "Verifying Browser", "Verifying your browser"),
        refuse_message="Refused: ARAR record page not ready — stop and report.",
        ready=lambda t: isinstance(t, str) and len(t) > 80,
    )
    if "Resource not found" in text or "404" in (browser.evaluate("() => document.title") or ""):
        sys.exit(f"No record for id {doc_id!r}")
    meta_raw = browser.evaluate(JS_CONTENT_PDFS)
    pdfs = [u for u in (meta_raw if isinstance(meta_raw, list) else []) if isinstance(u, str)]
    content_url = browser.evaluate(js_content_url_for_edition(eid))
    if content_url:
        browser.navigate(
            content_url,
            settle=True,
            settle_timeout_sec=90,
            anticf_host=HOST,
            raise_on_settle_fail=False,
        )
        time.sleep(3)
        retry_after_browser_check(browser, content_url)
        raw = browser.evaluate(JS_CONTENT_PDFS)
        for u in raw if isinstance(raw, list) else []:
            if isinstance(u, str) and u not in pdfs:
                pdfs.append(u)
    out = text
    if pdfs:
        out += "\n\nPDFs:\n" + "\n".join(pdfs)
    else:
        out += "\n\nPDFs: (none found on content viewer — open edition /content manually)"
    return out + f"\nURL: {url}"


def cmd_check(_args: argparse.Namespace) -> None:
    fleet_browser.PAUSE = 0
    meta = http_get(f"{BASE}/dlibra/docmetadata?id=325324&from=publication")
    ok = "325324" in meta or "docmetadata" in meta.lower()
    print({"ok": ok, "sample_id": 325324, "note": "Search uses profile arar + results URL"})


def cmd_search(args: argparse.Namespace) -> None:
    if not args.query.strip():
        sys.exit("Need a search query.")
    with Browser("arar", profile="arar") as browser:
        print(run_search(browser, args.query, args.page or 0))


def cmd_record(args: argparse.Namespace) -> None:
    with Browser("arar", profile="arar") as browser:
        print(run_record(browser, args.doc_id))


def cmd_pdf(args: argparse.Namespace) -> None:
    url = content_pdf_url(args.doc_id, args.filename)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    if http_download_pdf(url, out):
        print(f"Wrote {out.stat().st_size} bytes to {out}\n{url}")
        return
    out.unlink(missing_ok=True)
    with Browser("arar", profile="arar") as browser:
        browser.resize(1440, 900)
        browser.navigate(f"{BASE}/", settle=False)
        data = pdf_browser_fetch.fetch_pdf_bytes(browser, url)
    if not data.startswith(b"%PDF"):
        sys.exit("Refused or not a PDF — stop and report (login or block).")
    out.write_bytes(data)
    print(f"Wrote {len(data)} bytes to {out}\n{url}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check").set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="Simple search (one page per run)")
    sea.add_argument("query")
    sea.add_argument("--page", type=int, default=0, help="Results page p= (0-based)")
    sea.set_defaults(func=cmd_search)

    rec = sub.add_parser("record", help="docmetadata page for dLibra object id")
    rec.add_argument("doc_id", help="e.g. 325324")
    rec.set_defaults(func=cmd_record)

    pdf = sub.add_parser("pdf", help="Download /Content/<id>/<file>.pdf")
    pdf.add_argument("doc_id")
    pdf.add_argument("filename", help="PDF file name under Content id")
    pdf.add_argument("-o", "--output", required=True, help="Output path")
    pdf.set_defaults(func=cmd_pdf)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
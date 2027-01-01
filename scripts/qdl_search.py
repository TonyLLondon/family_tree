#!/usr/bin/env python3
"""Qatar Digital Library (qdl.qa) — catalogue search, archive pages, IIIF facsimiles.

British Library partnership; Cloudflare on anonymous HTTP (``cf-mitigated: challenge``).
Profile ``qdl`` + ``retry_after_browser_check`` before catalogue and IIIF work.

    .venv/bin/python scripts/qdl_search.py check
    .venv/bin/python scripts/qdl_search.py search Persia
    .venv/bin/python scripts/qdl_search.py archive /en/archive/81055/vdc_100038378586.0x0003e2
    .venv/bin/python scripts/qdl_search.py pages /en/archive/81055/vdc_100038378586.0x0003e2 -o manual/qdl-macdonald-108
    .venv/bin/python scripts/qdl_search.py pdf /en/archive/81055/vdc_100038378586.0x0003e2 -o manual/item.pdf

Policy: policies/automated-source-access.md, policies/browser-checks.md.
"""
from __future__ import annotations

import argparse
import json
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
HOST = "www.qdl.qa"
BASE = f"https://{HOST}"
UA = "Mozilla/5.0 (compatible; family-tree-research/1.0)"
VERIFY_MARKERS = (
    "Just a moment",
    "Performing security verification",
    "security service to protect",
    "Verifying your browser",
)

JS_RESULTS = """() => {
  const rows = [...document.querySelectorAll('a[href*="/archive/"]')]
    .filter(a => a.innerText.trim().length > 2)
    .slice(0, 25)
    .map(a => a.href + '\\t' + a.innerText.replace(/\\s+/g, ' ').trim().slice(0, 100));
  return rows.join('\\n') || document.body.innerText.slice(0, 2500);
}"""

JS_FORM_SEARCH = """async (query) => {
  const inp = document.querySelector('input[type="search"], #edit-search, input[name="search"]');
  if (inp) {
    inp.value = query;
    inp.dispatchEvent(new Event('input', {bubbles: true}));
    const form = inp.closest('form');
    if (form) form.requestSubmit?.() || form.submit();
    else document.querySelector('button[type="submit"], .search-button')?.click();
    await new Promise(r => setTimeout(r, 5000));
  }
  const rows = [...document.querySelectorAll('a[href*="/archive/"]')]
    .filter(a => a.innerText.trim().length > 2)
    .slice(0, 25)
    .map(a => a.href + '\\t' + a.innerText.replace(/\\s+/g, ' ').trim().slice(0, 100));
  return rows.join('\\n') || document.body.innerText.slice(0, 2500);
}"""

JS_ARCHIVE = """() => {
  const t = (document.querySelector('main, .archive-record, #content') || document.body).innerText;
  return t.replace(/\\s+/g, ' ').trim().slice(0, 7000);
}"""

JS_RECORD_SCRAPE = """() => JSON.stringify({
  title: document.title,
  pdf: (() => {
    for (const a of document.querySelectorAll('a[href]')) {
      const t = (a.innerText || '').trim();
      const h = a.href || '';
      if (/download\\s*pdf/i.test(t) || /\\/download\\//i.test(h) || /[?&]download/i.test(h)) {
        return h;
      }
    }
    return '';
  })(),
  manifest: (() => {
    const m = document.querySelector('a[href*="/iiif/"][href*="/manifest"]');
    if (m) return m.href;
    const path = location.pathname.replace('/archive/', '/iiif/');
    if (path.includes('/iiif/')) return location.origin + path + (path.endsWith('/manifest') ? '' : '/manifest');
    return '';
  })(),
  itemCount: (() => {
    const m = document.body.innerText.match(/(\\d+)\\s+items?\\s+in\\s+this\\s+record/i);
    return m ? parseInt(m[1], 10) : 0;
  })(),
  viewerImg: (() => {
    const img = [...document.querySelectorAll('img[src]')].find(i =>
      /iiif|jp2|images\\.qdl/i.test(i.src) && !/logo|spinner|favicon/i.test(i.src));
    return img ? img.src : '';
  })(),
})"""


def archive_path(path_or_url: str) -> str:
    raw = path_or_url.strip()
    if raw.startswith("http://") or raw.startswith("https://"):
        return urllib.parse.urlparse(raw).path.split("?")[0]
    return raw if raw.startswith("/") else "/" + raw.lstrip("/")


def manifest_url_for(path: str) -> str:
    p = archive_path(path)
    if "/archive/" not in p:
        sys.exit(f"Not an archive path: {path!r}")
    return BASE + p.replace("/archive/", "/iiif/", 1).rstrip("/") + "/manifest"


def retry_after_browser_check(browser: Browser, url: str) -> None:
    from fleet_challenges import CHALLENGE_MARKERS, settle_page

    markers = VERIFY_MARKERS + CHALLENGE_MARKERS
    for _ in range(3):
        blob = browser.evaluate(
            "() => (document.title || '') + '\\n' + ((document.body && document.body.innerText) || '').slice(0, 900)"
        )
        if not any(m in (blob or "") for m in markers):
            return
        browser.focus()
        settle_page(browser.lease, timeout_sec=90, anticf_host=HOST, focus=True)
        browser.navigate(
            url,
            settle=True,
            settle_timeout_sec=120,
            anticf_host=HOST,
            raise_on_settle_fail=False,
        )
        time.sleep(3)
    sys.exit("Refused: qdl.qa Cloudflare check not cleared — stop and report.")


def open_qdl(browser: Browser, url: str, *, warmup: bool = True) -> None:
    browser.resize(1440, 900)
    browser.focus()
    if warmup:
        home = f"{BASE}/en"
        browser.navigate(home, settle=True, settle_timeout_sec=120, anticf_host=HOST, raise_on_settle_fail=False)
        retry_after_browser_check(browser, home)
    browser.navigate(url, settle=True, settle_timeout_sec=120, anticf_host=HOST, raise_on_settle_fail=False)
    retry_after_browser_check(browser, url)
    for _ in range(12):
        time.sleep(2)
        raw = browser.evaluate(JS_RECORD_SCRAPE) or "{}"
        data = json.loads(raw)
        title = data.get("title") or ""
        if "Just a moment" in title:
            continue
        if data.get("viewerImg") or data.get("itemCount") or re.search(r"IOR/|items in this record", title, re.I):
            return
    retry_after_browser_check(browser, url)


def cookie_header(browser: Browser) -> str:
    return str(browser.evaluate("() => document.cookie") or "")


def http_with_cookies(url: str, cookie: str) -> bytes:
    time.sleep(0)  # caller paces between downloads
    req = urllib.request.Request(
        url,
        headers={"User-Agent": UA, "Cookie": cookie, "Referer": BASE + "/"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def fetch_json_in_browser(browser: Browser, url: str) -> dict:
    esc = url.replace("\\", "\\\\").replace("'", "%27")
    js = f"""async () => {{
  const r = await fetch('{esc}', {{ credentials: 'include' }});
  if (!r.ok) return JSON.stringify({{ error: 'HTTP:' + r.status }});
  return await r.text();
}}"""
    raw = browser.evaluate(js)
    if not raw:
        sys.exit(f"Empty manifest response for {url}")
    if raw.startswith("{") and '"error"' in raw[:40]:
        data = json.loads(raw)
        sys.exit(f"Refused: manifest {data.get('error')} for {url}")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        sys.exit(f"Not JSON from {url}: {raw[:200]!r}")


def iiif_delivery_url(resource_id: str) -> str:
    rid = resource_id.strip().split("/full/")[0].rstrip("/")
    if rid.endswith("/info.json"):
        rid = rid[: -len("/info.json")]
    if "/iiif/images/" not in rid:
        return rid
    return f"{rid}/full/!1200,1200/0/default.jpg"


def image_urls_from_manifest(manifest: dict) -> list[str]:
    found: list[str] = []

    def walk(node) -> None:
        if isinstance(node, dict):
            images = node.get("images")
            if isinstance(images, list):
                for img in images:
                    if not isinstance(img, dict):
                        continue
                    res = img.get("resource") or {}
                    rid = res.get("@id") or res.get("id") or ""
                    if isinstance(rid, str) and "/iiif/" in rid:
                        found.append(iiif_delivery_url(rid))
            rid = node.get("@id") or node.get("id")
            if isinstance(rid, str) and "/iiif/images/" in rid and rid.endswith(".jp2"):
                found.append(iiif_delivery_url(rid))
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(manifest)
    out: list[str] = []
    seen: set[str] = set()
    for u in found:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def download_binary(browser: Browser, url: str, dest: Path, cookie: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = http_with_cookies(url, cookie)
        if len(data) > 200 and not data.lstrip()[:1] in (b"{", b"<"):
            dest.write_bytes(data)
            return
    except urllib.error.HTTPError as err:
        if err.code not in (401, 403, 404):
            sys.exit(f"HTTP {err.code} for {url}")
    data = pdf_browser_fetch.fetch_pdf_bytes(browser, url, deadline_sec=600)
    dest.write_bytes(data)


def cmd_check(_args: argparse.Namespace) -> None:
    test_path = "/en/archive/81055/vdc_100038378586.0x00047b"
    test_url = BASE + test_path
    curl_code = 0
    try:
        req = urllib.request.Request(test_url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=20) as resp:
            curl_code = resp.status
    except urllib.error.HTTPError as err:
        curl_code = err.code
    except urllib.error.URLError:
        curl_code = -1
    with Browser("qdl", profile="qdl") as browser:
        open_qdl(browser, test_url, warmup=True)
        meta = json.loads(browser.evaluate(JS_RECORD_SCRAPE) or "{}")
        ok = "Just a moment" not in (meta.get("title") or "") and (
            bool(meta.get("viewerImg")) or meta.get("itemCount", 0) > 0
        )
        print(
            {
                "ok": ok,
                "curl_http": curl_code,
                "title": meta.get("title"),
                "items": meta.get("itemCount"),
                "has_viewer_img": bool(meta.get("viewerImg")),
                "profile": "qdl",
            }
        )
        if not ok:
            sys.exit(1)


def search(args: argparse.Namespace, browser: Browser) -> None:
    q = urllib.parse.quote(args.query)
    direct = f"{BASE}/en/search/site/{q}"
    open_qdl(browser, direct, warmup=True)
    browser.wait(3)
    text = browser.evaluate(JS_RESULTS)
    if not text or len(text) < 40:
        open_qdl(browser, f"{BASE}/en/search", warmup=False)
        browser.wait(3)
        text = browser.evaluate(f"async () => ({JS_FORM_SEARCH})({args.query!r})")
    print(text)


def archive(args: argparse.Namespace, browser: Browser) -> None:
    path = archive_path(args.path)
    url = BASE + path
    open_qdl(browser, url, warmup=True)
    print(browser.evaluate(JS_ARCHIVE))


def pages(args: argparse.Namespace, browser: Browser) -> None:
    path = archive_path(args.path)
    url = BASE + path
    open_qdl(browser, url, warmup=True)
    scrape = json.loads(browser.evaluate(JS_RECORD_SCRAPE) or "{}")
    murl = scrape.get("manifest") or manifest_url_for(path)
    manifest = fetch_json_in_browser(browser, murl)
    urls = image_urls_from_manifest(manifest)
    if not urls:
        sys.exit("No IIIF image URLs in manifest — viewer may be blank; stop and report.")
    limit = args.limit or len(urls)
    urls = urls[: max(1, limit)]
    out_dir = Path(args.output)
    cookie = cookie_header(browser)
    for idx, img_url in enumerate(urls, start=1):
        dest = out_dir / f"p{idx:03d}.jpg"
        if idx > 1:
            time.sleep(fleet_browser.PAUSE)
        download_binary(browser, img_url, dest, cookie)
        print(f"Wrote {dest} ({dest.stat().st_size} bytes)")
    print(f"{len(urls)} page(s) from {murl}")


def pdf_cmd(args: argparse.Namespace, browser: Browser) -> None:
    path = archive_path(args.path)
    url = BASE + path
    open_qdl(browser, url, warmup=True)
    scrape = json.loads(browser.evaluate(JS_RECORD_SCRAPE) or "{}")
    pdf_url = (scrape.get("pdf") or "").strip()
    if not pdf_url:
        sys.exit("No Download PDF link on record page — stop and report.")
    out = Path(args.output)
    curl_code = None
    try:
        req = urllib.request.Request(pdf_url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as resp:
            curl_code = resp.status
            head = resp.read(8)
    except urllib.error.HTTPError as err:
        curl_code = err.code
        head = b""
    print({"pdf_url": pdf_url, "curl_without_session": curl_code, "head": head[:8]})
    if curl_code == 200 and head.startswith(b"%PDF"):
        print("Plain curl works when clearance exists; downloading via browser session.")
    elif curl_code == 403:
        print("HTTP 403 without browser cookies (expected behind Cloudflare).", file=sys.stderr)
    download_binary(browser, pdf_url, out, cookie_header(browser))
    with out.open("rb") as fh:
        if fh.read(5) != b"%PDF":
            sys.exit("Refused or not a PDF after download — not a plain file refusal if check cleared.")
    print(f"Wrote {out.stat().st_size} bytes to {out}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check").set_defaults(func=None)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.set_defaults(func=search)

    arc = sub.add_parser("archive")
    arc.add_argument("path", help="Archive path or full URL")
    arc.set_defaults(func=archive)

    pag = sub.add_parser("pages", help="IIIF page JPEGs for one record (10 s apart)")
    pag.add_argument("path")
    pag.add_argument("-o", "--output", required=True)
    pag.add_argument("--limit", type=int, default=0, help="Max pages (default: all in manifest)")
    pag.set_defaults(func=pages)

    pdf_p = sub.add_parser("pdf", help="Download PDF from record page when offered")
    pdf_p.add_argument("path")
    pdf_p.add_argument("-o", "--output", required=True)
    pdf_p.set_defaults(func=pdf_cmd)

    args = parser.parse_args()
    if args.command == "check":
        cmd_check(args)
        return
    with Browser("qdl", profile="qdl") as browser:
        browser.pace()
        args.func(args, browser)


if __name__ == "__main__":
    main()
"""Shared helpers for Veridian newspaper portals (DIGAR, e-newspaperarchives.ch)."""
from __future__ import annotations

import base64
import re
import urllib.parse

import fleet_browser
import fleet_challenges

REFUSALS = fleet_browser.REFUSALS + ("Just a moment", "Verifying your browser", "Enable cookies")

ENEWSPAPER_HOST = "www.e-newspaperarchives.ch"


def anticf_host_for(host: str) -> str:
    host = host.lower().lstrip(".")
    if host == ENEWSPAPER_HOST or host.endswith("e-newspaperarchives.ch"):
        return "e-newspaperarchives.ch"
    return ""


def has_cf_clearance(browser: fleet_browser.Browser) -> bool:
    return bool(browser.evaluate(fleet_challenges.JS_HAS_CLEARANCE))


def navigate_kw_for_host(host: str) -> dict:
    cf_host = anticf_host_for(host)
    kw: dict = {"settle": True, "settle_timeout_sec": 180 if cf_host else 120}
    if cf_host:
        kw["anticf_host"] = cf_host
    return kw


def search_url_publication_query(host: str, publication: str, query: str) -> str:
    """DIGAR-style article search scoped with ``puq`` (seen on live fleet tabs)."""
    q = urllib.parse.quote(query)
    pu = urllib.parse.quote(publication.strip().lower())
    return (
        f"https://{host}/?a=q&hs=1&r=1&results=1&"
        f"txf=txIN%7CtxTI%7CtxAU%7CtxTA&txq={q}&puq={pu}&"
        "e=-------et-25--1--txt-txIN%7CtxTI%7CtxAU%7CtxTA-------------"
    )


def search_url(host: str, query: str, *, lang: str = "en", page: int = 1) -> str:
    enc = urllib.parse.quote(query, safe="")
    start = (max(1, page) - 1) * 20 + 1
    return (
        f"https://{host}/?a=q&l={lang}"
        f"&e=-------{lang}-20--{start}--txt-txIN-{enc}----"
    )


JS_PUBLICATION_SUBMIT = """(query) => {
  const inp = [...document.querySelectorAll('input[type=text], input[type=search]')]
    .find(i => i.offsetParent && !i.hidden);
  if (!inp) return false;
  inp.value = query;
  inp.dispatchEvent(new Event('input', {bubbles: true}));
  const btn = [...document.querySelectorAll('button, input[type=submit]')]
    .find(e => /otsi|find|suche|search|sök/i.test(e.innerText || e.value || ''));
  if (btn) btn.click();
  else inp.form?.requestSubmit?.();
  return true;
}"""


def static_pdf_url(host: str, oid: str) -> str:
    return f"https://{host}/?a=is&oid={urllib.parse.quote(oid)}&type=staticpdf"


def reader_url(host: str, doc_id: str) -> str:
    return f"https://{host}/?a=d&d={urllib.parse.quote(doc_id)}"


JS_ACCEPT_COOKIES = """() => {
  const btn = [...document.querySelectorAll('button')].find(b => /accept all/i.test(b.innerText));
  btn?.click();
  return !!btn;
}"""

JS_SEARCH_RESULTS = """() => {
  const bad = document.body.innerText.slice(0, 400);
  if (/Just a moment|Verifying your browser/i.test(bad)) return '';
  const rows = [];
  for (const a of document.querySelectorAll('a[href*="a=d&d="], a[href*="a=d&"][href*="d="]')) {
    const href = a.href;
    if (!href.includes('a=d')) continue;
    const text = a.innerText.replace(/\\s+/g, ' ').trim().slice(0, 120);
    if (text) rows.push(href + '\\t' + text);
  }
  if (rows.length) return rows.slice(0, 25).join('\\n');
  const hitLine = document.body.innerText.match(/[\\d,]+\\s+(results?|tulemust|Treffer)/i);
  if (hitLine) {
    const slice = document.body.innerText.slice(
      document.body.innerText.indexOf(hitLine[0]),
      document.body.innerText.indexOf(hitLine[0]) + 2800
    );
    return slice.replace(/\\s+/g, ' ').trim();
  }
  const block = document.querySelector('#results, .results, .search-results, table.result') || document.body;
  const t = block.innerText.replace(/\\s+/g, ' ').trim();
  return t.length > 80 && !/Publication All publications/.test(t) ? t.slice(0, 3500) : '';
}"""

JS_DOWNLOAD_PDF = """async (url) => {
  const resp = await fetch(url, {credentials: 'include'});
  if (!resp.ok) return {error: resp.status + ' ' + resp.statusText};
  const buf = await resp.arrayBuffer();
  let bin = '';
  const bytes = new Uint8Array(buf);
  const step = 0x8000;
  for (let i = 0; i < bytes.length; i += step) {
    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + step));
  }
  return {data: btoa(bin), bytes: bytes.length};
}"""


def run_search(
    browser: fleet_browser.Browser,
    host: str,
    query: str,
    *,
    lang: str = "en",
    page: int = 1,
    publication: str | None = None,
) -> str:
    browser.resize(1440, 900)
    browser.focus()
    settle_kw = navigate_kw_for_host(host)
    cf_host = anticf_host_for(host)
    if cf_host:
        home = f"https://{host}/?l={lang}"
        browser.navigate(home, **settle_kw)
        browser.wait(2)
        if not has_cf_clearance(browser):
            browser.focus()
            browser.wait(5)
    if publication:
        url = search_url_publication_query(host, publication, query)
        browser.navigate(url, **settle_kw)
        browser.wait(2)
        browser.evaluate(JS_ACCEPT_COOKIES)
    else:
        url = search_url(host, query, lang=lang, page=page)
        browser.navigate(url, **settle_kw)
        browser.wait(2)
        browser.evaluate(JS_ACCEPT_COOKIES)
    text = ""
    for _ in range(12):
        text = browser.evaluate(JS_SEARCH_RESULTS)
        if text:
            return text
        browser.wait(2)
    shown = browser.evaluate(
        "() => document.title + ' | ' + document.body.innerText.slice(0, 300)"
    )
    if any(word in shown for word in REFUSALS):
        raise SystemExit(f"Refused. Stop and report it: {shown}")
    raise SystemExit(f"No search results to read. Page shows: {shown}")


def run_pdf(browser: fleet_browser.Browser, host: str, oid: str, dest: str) -> None:
    url = static_pdf_url(host, oid)
    browser.pace()
    browser.navigate(url, **navigate_kw_for_host(host))
    browser.wait(2)
    browser.evaluate(JS_ACCEPT_COOKIES)
    value = browser.evaluate(f"async () => ({JS_DOWNLOAD_PDF})({url!r})")
    if value.get("error"):
        raise SystemExit(f"PDF fetch failed: {value['error']}")
    data = base64.b64decode(value["data"])
    if not data.startswith(b"%PDF"):
        raise SystemExit("Download is not a PDF; stop and report.")
    open(dest, "wb").write(data)
    print(dest, f"({len(data)} bytes)")


def reval_oid(date_yyyymmdd: str) -> str:
    if not re.fullmatch(r"\d{8}", date_yyyymmdd):
        raise ValueError("date must be YYYYMMDD")
    return f"revalschezeitung{date_yyyymmdd}"
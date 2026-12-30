#!/usr/bin/env python3
"""Universitäts- und Landesbibliothek Bonn — digital collections search.

    scripts/bonn_ulb.py search "Translatio"
    scripts/bonn_ulb.py periodicals [--page 1]
    scripts/bonn_ulb.py issues VOLUME_ID... -o DIR      # page list -> DIR/issues.json
    scripts/bonn_ulb.py read DIR --find 'regex'         # fetch each page, Tesseract (fas), search

Quick search: ``/search/quick?query=…`` (links contain ``titleinfo``).
Persian periodicals hub: ``/topic/titles/3080607`` (page 2: ``?offset=21``).

Profile ``bonn-ulb``. See policies/automated-source-access.md § Bonn ULB.
"""
from __future__ import annotations

import argparse
import base64
import json
import pathlib
import re
import subprocess
import urllib.parse

import fleet_browser

BASE = "https://digitale-sammlungen.ulb.uni-bonn.de"
PERIODICALS_TOPIC = "3080607"
PAGE_SIZE = 21

JS_QUICK_RESULTS = """() => {
  if (/Verifying your browser|Just a moment/i.test(document.body.innerText)) return '';
  const links = [...document.querySelectorAll('a[href*="titleinfo"]')]
    .slice(0, 30)
    .map(a => a.href + '\\t' + a.innerText.replace(/\\s+/g, ' ').trim().slice(0, 100));
  return links.join('\\n') || document.body.innerText.replace(/\\s+/g, ' ').trim().slice(0, 3500);
}"""

JS_TOPIC_RESULTS = """() => {
  const links = [...document.querySelectorAll('a[href*="titleinfo"]')]
    .slice(0, 40)
    .map(a => a.href + '\\t' + a.innerText.replace(/\\s+/g, ' ').trim().slice(0, 100));
  return links.join('\\n') || document.body.innerText.slice(0, 3000);
}"""


def cmd_search(args, browser: fleet_browser.Browser) -> None:
    q = urllib.parse.quote(args.query)
    url = f"{BASE}/search/quick?query={q}"
    browser.navigate(url)
    browser.wait(5)
    text = browser.evaluate(JS_QUICK_RESULTS)
    if not text:
        raise SystemExit("Bonn quick search returned no results (challenge or empty)")
    print(text)


def cmd_periodicals(args, browser: fleet_browser.Browser) -> None:
    offset = (max(1, args.page) - 1) * PAGE_SIZE
    path = f"/topic/titles/{PERIODICALS_TOPIC}"
    if offset:
        path += f"?offset={offset}"
    browser.navigate(f"{BASE}{path}")
    browser.wait(5)
    print(browser.evaluate(JS_TOPIC_RESULTS))


JS_PAGE_LIST = """async () => {
  const r = await fetch('/oai?verb=GetRecord&metadataPrefix=mets&identifier=%s');
  if (!r.ok) return 'ERR ' + r.status;
  const x = new DOMParser().parseFromString(await r.text(), 'application/xml');
  const all = n => [...x.getElementsByTagNameNS('*', n)];
  const files = {};
  for (const f of all('file')) { const l = f.getElementsByTagNameNS('*', 'FLocat')[0]; files[f.getAttribute('ID')] = l && l.getAttributeNS('http://www.w3.org/1999/xlink', 'href'); }
  const pmap = {};
  for (const p of all('div').filter(d => d.getAttribute('TYPE') === 'page')) pmap[p.getAttribute('ID')] = [...p.getElementsByTagNameNS('*', 'fptr')].map(q => files[q.getAttribute('FILEID')]);
  const links = {};
  for (const l of all('smLink')) { const a = l.getAttributeNS('http://www.w3.org/1999/xlink', 'from'); (links[a] = links[a] || []).push(l.getAttributeNS('http://www.w3.org/1999/xlink', 'to')); }
  return JSON.stringify(all('div').filter(d => d.getAttribute('TYPE') === 'issue').map(d => [d.getAttribute('ORDER'), d.getAttribute('LABEL'), (links[d.getAttribute('ID')] || []).map(i => [i, pmap[i]])]));
}"""

JS_PAGE_IMAGE = """async () => {
  const r = await fetch('/download/webcache/0/%s');
  if (!r.ok) return 'ERR ' + r.status;
  const b = await r.blob();
  if (!b.type.startsWith('image')) return 'ERR type ' + b.type;
  return await new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(b); });
}"""


def cmd_issues(args, browser: fleet_browser.Browser) -> None:
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    browser.navigate(f"{BASE}/periodical/titleinfo/{args.volumes[0]}")
    browser.wait(5)
    issues = []
    for volume in args.volumes:
        browser.pace()
        text = browser.evaluate(JS_PAGE_LIST % volume)
        if not text or text.startswith("ERR"):
            raise SystemExit(f"STOP {volume} {str(text)[:200]}")
        got = json.loads(text)
        print(volume, "issues", len(got), "pages", sum(len(i[2]) for i in got))
        issues += [[i[0], f"vol {volume}: {i[1]}", i[2]] for i in got]
    (out / "issues.json").write_text(json.dumps(issues))


def cmd_read(args, browser: fleet_browser.Browser) -> None:
    """Resumable: pages with a saved text are skipped; matching pages keep their image."""
    d = pathlib.Path(args.dir)
    (d / "txt").mkdir(exist_ok=True)
    (d / "hit").mkdir(exist_ok=True)
    key = re.compile(args.find)
    jobs = [
        (page[0].replace("phys", ""), f"{label} issue {order} p{n}")
        for order, label, pages in json.loads((d / "issues.json").read_text())
        for n, page in enumerate(pages, 1)
    ]
    jobs = [j for j in jobs if not (d / "txt" / f"{j[0]}.txt").exists()]
    print("to read", len(jobs), flush=True)
    browser.navigate(f"{BASE}/topic/titles/{PERIODICALS_TOPIC}")
    browser.wait(5)
    for n, (pid, label) in enumerate(jobs):
        browser.pace()
        data = browser.evaluate(JS_PAGE_IMAGE % pid)
        if not data or data.startswith("ERR"):
            raise SystemExit(f"STOP {pid} {str(data)[:200]}")
        image = d / "hit" / f"{pid}.jpg"
        image.write_bytes(base64.b64decode(data.split(",", 1)[1]))
        text = subprocess.run(
            ["tesseract", str(image), "-", "-l", "fas", "--psm", "3"], capture_output=True, text=True, check=True
        ).stdout
        (d / "txt" / f"{pid}.txt").write_text(text)
        found = sorted(set(key.findall(text)))
        if found:
            line = f"{pid} {found} | {label} | {len(text)} chars"
            print(line, flush=True)
            with open(d / "hits.log", "a") as log:
                log.write(line + "\n")
        else:
            image.unlink()
        if n % 40 == 0:
            print("progress", n, flush=True)
    print("done")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sea = sub.add_parser("search")
    sea.add_argument("query")
    sea.set_defaults(func=cmd_search)

    per = sub.add_parser("periodicals", help="Persian-orient periodicals title list (topic 3080607)")
    per.add_argument("--page", type=int, default=1)
    per.set_defaults(func=cmd_periodicals)

    iss = sub.add_parser("issues", help="page list of one or more periodical volumes")
    iss.add_argument("volumes", nargs="+")
    iss.add_argument("-o", "--out", required=True)
    iss.set_defaults(func=cmd_issues)

    rd = sub.add_parser("read", help="read every page in DIR/issues.json and search the text")
    rd.add_argument("dir")
    rd.add_argument("--find", required=True)
    rd.set_defaults(func=cmd_read)

    args = parser.parse_args()
    fleet_browser.PAUSE = 10
    with fleet_browser.Browser("bonn-ulb", profile="bonn-ulb") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
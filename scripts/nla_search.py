#!/usr/bin/env python3
"""National Library of Armenia digital search (search.nla.am): full text of ~802,000 scanned periodical issues.

  search "Դաւիթ խան Սագինեան" [--mode phrase] [--page N] [--from 1846 --to 1920] [--save hits.json]
  page DOC_ID PAGE [PAGE ...]      machine text of scanned pages
  pdf DOC_ID -o out.pdf            the whole issue

Uses the site's own JSON through browser-fleet profile `nla-haygirk`, 10 s apart.
Stops at the first refusal (policies/automated-source-access.md). Spellings matter: the machine
text splits words at line ends, and classical (Սագինեան) and reformed (Սագինյան) forms differ.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fleet_browser import Browser  # noqa: E402

BASE = "https://search.nla.am"
PACE = 10
SLICE = 700_000


def open_site(b: Browser) -> None:
    b.navigate(BASE + "/")
    b.wait(12)


def get_text(b: Browser, path: str) -> str:
    """Fetch inside the page in the background, then poll, so long answers do not time out."""
    b.evaluate(
        "() => { window.__r=null; fetch(%s).then(async r=>{window.__r={s:r.status,t:await r.text()}})"
        ".catch(e=>{window.__r={s:0,t:String(e)}}); return 1 }" % json.dumps(path)
    )
    for _ in range(20):
        b.wait(3)
        state = b.evaluate("() => window.__r ? window.__r.s+':'+window.__r.t.length : ''")
        if state:
            break
    else:
        sys.exit("No answer within 60 s: " + path)
    status, size = (int(x) for x in state.split(":"))
    if status != 200:
        sys.exit(f"Refused or failed: HTTP {status} {path}")
    return "".join(
        b.evaluate(f"() => window.__r.t.slice({i},{i + 60000})") for i in range(0, size, 60000)
    )


def get_json(b: Browser, path: str) -> dict:
    return json.loads(get_text(b, path))


def clean(s: str) -> str:
    s = re.sub(r"</?mark>", "**", s)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query", nargs="+", help="one or more searches, run in turn")
    s.add_argument("--mode", default="phrase")
    s.add_argument("--sort", default="relevance")
    s.add_argument("--page", type=int, default=1)
    s.add_argument("--from", dest="y1", default="")
    s.add_argument("--to", dest="y2", default="")
    s.add_argument("--param", action="append", default=[], help="extra key=value for the site's search")
    s.add_argument("--save", help="write the raw answers here as JSON")
    p = sub.add_parser("page")
    p.add_argument("doc")
    p.add_argument("pages", type=int, nargs="+")
    d = sub.add_parser("pdf")
    d.add_argument("doc")
    d.add_argument("-o", "--output", required=True)
    a = ap.parse_args()

    with Browser("nla-haygirk") as b:
        open_site(b)
        if a.cmd == "search":
            out = {}
            for n, q in enumerate(a.query):
                if n:
                    b.wait(PACE)
                args = {"q": q, "mode": a.mode, "sort": a.sort, "page": a.page,
                        "collection": "", "subcollection": "", "language": ""}
                if a.y1:
                    args["year_from"] = a.y1
                if a.y2:
                    args["year_to"] = a.y2
                args.update(x.split("=", 1) for x in a.param)
                out[q] = get_json(b, "/api/search?" + urlencode(args))
                print("##", q)
                r = out[q]
                print({k: v for k, v in r.items() if not isinstance(v, (list, dict))})
                for h in next((v for v in r.values() if isinstance(v, list) and v and isinstance(v[0], dict)), []):
                    head = {k: v for k, v in h.items() if isinstance(v, (str, int)) and len(str(v)) < 90}
                    print("*", json.dumps(head, ensure_ascii=False))
                    for t in strings(h):
                        if "<mark>" in t:
                            c = clean(t)
                            i = c.find("**")
                            print("    …", c[max(0, i - 250): i + 350])
            if a.save:
                Path(a.save).write_text(json.dumps(out, ensure_ascii=False, indent=1))
        elif a.cmd == "page":
            for n, k in enumerate(a.pages):
                if n:
                    b.wait(PACE)
                text = get_text(b, f"/api/documents/{a.doc}/export?format=txt&page={k}")
                print(f"## page {k}")
                print(re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", text)))
        else:
            b.evaluate(
                "() => { window.__p=null; fetch('/api/documents/%s/pdf').then(async r=>{"
                "window.__p={s:r.status,b:new Uint8Array(await r.arrayBuffer())}}); return 1 }" % a.doc
            )
            for _ in range(60):
                b.wait(5)
                st = b.evaluate("() => window.__p ? window.__p.s+':'+window.__p.b.length : ''")
                if st:
                    break
            else:
                sys.exit("PDF did not arrive within 5 minutes")
            status, size = (int(x) for x in st.split(":"))
            if status not in (200, 206):
                sys.exit(f"Refused: HTTP {status}")
            buf = bytearray()
            for i in range(0, size, SLICE):
                buf += base64.b64decode(b.evaluate(
                    "() => { const u=window.__p.b.subarray(%d,%d); let s=''; for(let i=0;i<u.length;i+=8192)"
                    "s+=String.fromCharCode.apply(null,u.subarray(i,i+8192)); return btoa(s) }" % (i, i + SLICE)))
            Path(a.output).write_bytes(buf)
            print(f"Wrote {len(buf)} bytes to {a.output}")


if __name__ == "__main__":
    main()

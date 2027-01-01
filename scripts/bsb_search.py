#!/usr/bin/env python3
"""Munich Digital Collections (Bayerische Staatsbibliothek, digitale-sammlungen.de).

  bsb_search.py search '"Vincenzo Addobbati"' ...    titles and full texts, vault browser, 10 s apart
  bsb_search.py inside bsb10012068 Addobbati ...     words inside one volume, with image numbers
  bsb_search.py page bsb10012068 272 [N ...] -o DIR  save page images

`inside` and `page` use the library's public IIIF API, 5 s apart.
"""
import json, os, re, subprocess, sys, time, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
API = "https://api.digitale-sammlungen.de/iiif/"
STAMP = os.path.expanduser("~/.cache/family_tree/bsb-api_last_request")


def get(url):
    try:
        time.sleep(max(0, 5 - (time.time() - os.path.getmtime(STAMP))))
    except OSError:
        pass
    open(STAMP, "w").close()
    run = subprocess.run(["curl", "-sL", "-m", "90", "-w", "%{stderr}%{http_code}", url], capture_output=True)
    if run.stderr.strip()[-3:] != b"200":
        raise SystemExit(f"Refused or missing ({run.stderr.decode().strip()}). Stop: {url}")
    return run.stdout


def main(argv):
    if len(argv) < 2 or argv[0] not in ("search", "inside", "page"):
        raise SystemExit(__doc__)
    kind, rest = argv[0], argv[1:]
    if kind == "search":
        from fleet_browser import Browser

        js = """() => { const t = document.body.innerText; if (!/resulted in|no results|No results/.test(t)) return '';
          const l = [...new Set([...document.querySelectorAll('a[href*="/view/bsb"]')].map(a => a.href))];
          return t.slice(t.indexOf('Your search'), t.lastIndexOf('The MDZ')) + '\\n' + l.join('\\n') }"""
        with Browser("bsb", profile="bsb") as b:
            for q in rest:
                url = "https://www.digitale-sammlungen.de/en/search?" + urllib.parse.urlencode({"query": q})
                print(f"##### {q}\n" + "\n".join(x for x in b.read(url, js).splitlines() if x.strip()))
    elif kind == "inside":
        for q in rest[1:]:
            data = json.loads(get(f"{API}services/search/v1/{rest[0]}?" + urllib.parse.urlencode({"q": q})))
            where = {r["@id"]: re.search(r"canvas/(\d+)", str(r["on"])).group(1) for r in data.get("resources", [])}
            print(f"== {q}")
            for h in data.get("hits", []):
                pages = sorted({where.get(a, "?") for a in h["annotations"]})
                print(" ", ",".join(pages), " ".join((h.get("before", "")[-100:] + f"[{h['match']}]" + h.get("after", "")[:150]).split()))
    else:
        out = rest.index("-o")
        os.makedirs(rest[out + 1], exist_ok=True)
        for n in rest[1:out]:
            path = os.path.join(rest[out + 1], f"{rest[0]}_{int(n):05d}.jpg")
            with open(path, "wb") as f:
                f.write(get(f"{API}image/v2/{rest[0]}_{int(n):05d}/full/full/0/default.jpg"))
            print(path)


if __name__ == "__main__":
    main(sys.argv[1:])

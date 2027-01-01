#!/usr/bin/env python3
"""Zadar research library (dikaz.zkzd.hr): named items only, 10 s apart.

  dikaz.py info 170 [171 ...]            title, date, number of pages
  dikaz.py page 170 1 2 -o DIR           save page images (pages count from 1)

Read policies/automated-source-access.md first: the page viewer is closed to robots, and the user
approves items by name. Plain http only; the site has no working https, and the vault browser will not open it. Stops at the first refusal.
"""
import html, os, re, subprocess, sys, time

SITE = "http://dikaz.zkzd.hr/"
VIEWER = SITE + "admin/document_viewer/izbornik2.php"
STAMP = os.path.expanduser("~/.cache/family_tree/dikaz_last_request")


def get(url, *post):
    try:
        time.sleep(max(0, 10 - (time.time() - os.path.getmtime(STAMP))))
    except OSError:
        pass
    open(STAMP, "w").close()
    args = [a for p in post for a in ("-d", p)]
    run = subprocess.run(["curl", "-sL", "-m", "120", "-w", "%{stderr}%{http_code}", *args, url], capture_output=True)
    if run.stderr.strip()[-3:] != b"200":
        raise SystemExit(f"Refused or failed ({run.stderr.decode().strip()}). Stop: {url}")
    return run.stdout


def field_total(shell):
    found = re.search(r'id="vw_page_total" value="(\d+)"', shell)
    return int(found.group(1)) if found else "?"


def viewer(doc):
    shell = get(VIEWER, "viewer=1", f"docid={doc}", "page=0").decode("utf-8", "replace")
    field = lambda name: next(iter(re.findall(r'value="([^"]*)"', next(iter(re.findall(rf'<input[^>]*id="{name}"[^>]*>', shell)), ""))), "")
    return field("vw_fid"), field("vw_ext"), shell


def main(argv):
    if len(argv) < 2 or argv[0] not in ("info", "page"):
        raise SystemExit(__doc__)
    kind, rest = argv[0], argv[1:]
    if kind == "info":
        for doc in rest:
            page = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", get(f"{SITE}?pub=1&p={doc}&s=publ").decode("utf-8", "replace")))
            title = re.search(r"Naslov: (.{0,300}?)Kategorija", page)
            fid, ext, shell = viewer(doc)
            total = field_total(shell)
            print(doc, html.unescape(title.group(1)) if title else "no title", f"| file {fid}.{ext} | pages {total}")
    else:
        out = rest[rest.index("-o") + 1]
        os.makedirs(out, exist_ok=True)
        fid, ext, _ = viewer(rest[0])
        for n in rest[1:rest.index("-o")]:
            data = get(f"{VIEWER}?viewer=6&docid={rest[0]}&page={int(n) - 1}&fid={fid}&c=org&ext={ext}&doctype=0")
            if data[:2] != b"\xff\xd8" and data[:4] != b"\x89PNG":
                raise SystemExit(f"Page {n} is not an image: {data[:200]!r}")
            path = os.path.join(out, f"{rest[0]}_{int(n):03d}.jpg")
            open(path, "wb").write(data)
            print(path, len(data))


if __name__ == "__main__":
    main(sys.argv[1:])

#!/usr/bin/env python3
"""Archives cantonales vaudoises (davel-vd.ch) fetcher.

`harvest` opens DAVEL in a browser-fleet Chrome, lets the page's JavaScript
check run, and stores the resulting cookie. `get` reuses that cookie for plain
requests, one at a time with a pause between runs. It stops on a refusal.

    scripts/davel.py harvest
    scripts/davel.py search "Penthaz registre paroissial"
    scripts/davel.py volume eb-105-1            # description and PDF address
    scripts/davel.py download eb-105-1          # PDF into ~/.cache/family_tree/davel/
    .venv/bin/python scripts/davel.py pages eb-105-1 1-24 -o DIR    # thumbnail sheets
    .venv/bin/python scripts/davel.py pages eb-105-1 12,13 --width 1600 -o DIR
    scripts/davel.py get URL -o FILE

`search`, `volume`, `download` and `get` make paced requests. `pages` reads the
downloaded PDF and needs the project venv.
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://davel-vd.ch"
STATE = os.path.expanduser("~/.cache/family_tree/davel_session.json")
STAMP = os.path.expanduser("~/.cache/family_tree/davel_last_request")
PAUSE = 10.0
CACHE = os.path.expanduser("~/.cache/family_tree/davel")


def fleet(tool, **args):
    cmd = ["mcpbundles", "local", "call", "browser-fleet", tool, "--"]
    cmd += [f"{k}={v}" for k, v in args.items()]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=True).stdout
    result = json.loads(json.loads(out)["content_text"])
    if not result.get("ok"):
        raise SystemExit(f"{tool} failed: {result}")
    return result


def harvest(_args):
    lease = fleet("fleet_acquire", owner="davel-harvest", profile="family-tree")["lease_token"]
    try:
        fleet("fleet_navigate", lease_token=lease, url=BASE + "/", wait_until="load")
        for _ in range(6):
            time.sleep(5)
            value = fleet(
                "fleet_evaluate",
                lease_token=lease,
                function="() => ({c: document.cookie, ua: navigator.userAgent})",
            )["value"]
            if "js_verified=" in value["c"]:
                break
        else:
            raise SystemExit("No js_verified cookie: the check did not clear.")
    finally:
        fleet("fleet_release", lease_token=lease)
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    fd = os.open(STATE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        json.dump({"cookie": value["c"], "ua": value["ua"]}, fh)
    print(f"Session saved to {STATE}")


def pace():
    try:
        wait = PAUSE - (time.time() - os.path.getmtime(STAMP))
    except OSError:
        wait = 0
    if wait > 0:
        time.sleep(wait)
    os.makedirs(os.path.dirname(STAMP), exist_ok=True)
    open(STAMP, "w").close()


def fetch(url):
    """One paced request with the harvested cookie. Returns (final_url, body)."""
    url = url if url.startswith("http") else BASE + "/" + url.lstrip("/")
    if not url.startswith(BASE + "/"):
        raise SystemExit("Only davel-vd.ch addresses are fetched.")
    if not os.path.exists(STATE):
        raise SystemExit("No session. Run: scripts/davel.py harvest")
    with open(STATE) as fh:
        session = json.load(fh)
    pace()
    request = urllib.request.Request(url, headers={"Cookie": session["cookie"], "User-Agent": session["ua"]})
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            final, body = response.geturl(), response.read()
    except urllib.error.HTTPError as err:
        if err.code == 404:
            raise SystemExit("Not found: HTTP 404. No such page.")
        raise SystemExit(f"Refused or failed: HTTP {err.code}. Stop and report it.")
    if "js_challenge" in final or b"Verifying your browser" in body[:4000]:
        raise SystemExit("Session expired (check page returned). Run: scripts/davel.py harvest")
    return final, body


def save(path, body):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path + ".part", "wb") as fh:
        fh.write(body)
    os.replace(path + ".part", path)


def get(args):
    final, body = fetch(args.url)
    save(args.output, body)
    print(f"{len(body)} bytes -> {args.output}  ({final})")


def text_of(markup):
    markup = re.sub(r"<(script|style).*?</\1>", " ", markup, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup))).strip()


def search(args):
    query = urllib.parse.urlencode({"topLod": 0, "query": args.query, "limit": 50})
    _, body = fetch("informationobject/browse?" + query)
    found = 0
    for block in body.decode("utf-8", "replace").split("<article")[1:]:
        block = block.split("</article>")[0]
        link = re.search(r'href="(?:https://davel-vd\.ch)?/([a-z]+-[^"?]*)"', block)
        if link:
            found += 1
            print(f"{link.group(1):<14} {text_of('<a' + block)[:220]}")
    print(f"{found} results shown (first page only; narrow the query if it is missing).")


def volume_page(slug):
    """Volume page, kept in the cache so it is requested once."""
    path = os.path.join(CACHE, slug + ".html")
    if not os.path.exists(path):
        save(path, fetch(slug)[1])
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def pdf_link(markup):
    link = re.search(r'https://davel-vd\.ch/uploads/[^"]*\.pdf', markup)
    return link.group(0) if link else None


def volume(args):
    markup = volume_page(args.slug)
    text = text_of(markup)
    start = text.find("Portée et contenu")
    print(text[start:start + 700] if start >= 0 else "No description on the page.")
    print(pdf_link(markup) or "No PDF online.")


def pdf_path(slug):
    return os.path.join(CACHE, slug + ".pdf")


def download(args):
    path = pdf_path(args.slug)
    if os.path.exists(path):
        print(f"Already held: {path}")
        return
    link = pdf_link(volume_page(args.slug))
    if not link:
        raise SystemExit("No PDF online for this volume.")
    body = fetch(link)[1]
    if not body.startswith(b"%PDF"):
        raise SystemExit("The download is not a PDF. Stop and report it.")
    save(path, body)
    print(f"{len(body)} bytes -> {path}")


def page_numbers(spec, last):
    numbers = []
    for part in spec.split(","):
        lo, _, hi = part.partition("-")
        numbers += range(int(lo), int(hi or lo) + 1)
    return [n for n in numbers if 1 <= n <= last]


def pages(args):
    """Render PDF pages: sheets of eight, or single pages with --width."""
    try:
        import fitz
        from PIL import Image, ImageDraw
    except ImportError:
        raise SystemExit("Run with .venv/bin/python (needs pymupdf and Pillow).")
    if not os.path.exists(pdf_path(args.slug)):
        raise SystemExit(f"Not downloaded. Run: scripts/davel.py download {args.slug}")
    document = fitz.open(pdf_path(args.slug))
    numbers = page_numbers(args.pages, len(document))
    os.makedirs(args.output, exist_ok=True)

    def render(number, width):
        page = document[number - 1]
        zoom = width / page.rect.width
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)

    def write(image, name):
        path = os.path.join(args.output, name)
        image.save(path, quality=90)
        print(path)

    if args.width:
        for number in numbers:
            write(render(number, args.width), f"{args.slug}-p{number}.jpg")
        return
    for start in range(0, len(numbers), 8):
        group = numbers[start:start + 8]
        images = []
        for number in group:
            image = render(number, 520)
            draw = ImageDraw.Draw(image)
            draw.rectangle([0, 0, 34, 14], fill="white")
            draw.text((4, 2), str(number), fill="red")
            images.append(image)
        height = max(i.height for i in images)
        sheet = Image.new("RGB", (2080, height * ((len(images) + 3) // 4)), "white")
        for index, image in enumerate(images):
            sheet.paste(image, ((index % 4) * 520, (index // 4) * height))
        write(sheet, f"{args.slug}-sheet{group[0]:03d}.jpg")
    print(f"{len(document)} pages in the PDF.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("harvest").set_defaults(func=harvest)
    one = sub.add_parser("get")
    one.add_argument("url")
    one.add_argument("-o", "--output", required=True)
    one.set_defaults(func=get)
    find = sub.add_parser("search")
    find.add_argument("query")
    find.set_defaults(func=search)
    for name, func in (("volume", volume), ("download", download)):
        command = sub.add_parser(name)
        command.add_argument("slug", help="e.g. eb-105-1")
        command.set_defaults(func=func)
    sheet = sub.add_parser("pages")
    sheet.add_argument("slug")
    sheet.add_argument("pages", help="e.g. 1-24 or 12,13")
    sheet.add_argument("-o", "--output", required=True, help="folder for the images")
    sheet.add_argument("--width", type=int, help="render single pages at this pixel width")
    sheet.set_defaults(func=pages)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    sys.exit(main())

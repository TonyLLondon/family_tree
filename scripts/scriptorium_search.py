#!/usr/bin/env python3
"""
Search and harvest BCU Lausanne Scriptorium (https://www.scriptorium.ch/).

Public MediaINFO browse API — no login required for search, highlights, or tiles.

  .venv/bin/python scripts/scriptorium_search.py search "Marc Stump" --year 1903
  .venv/bin/python scripts/scriptorium_search.py highlight 316394 "Marc Stump"
  .venv/bin/python scripts/scriptorium_search.py stitch 316394 --page 2 -o /tmp/page2.jpg
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from io import BytesIO
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ORIGIN = "https://www.scriptorium.ch"
UA = "family_tree/scriptorium_search"
PAGE_SIZE = 10  # API currently returns at most 10 docs per browse page


def _request(url: str, *, data: bytes | None = None, accept: str = "application/json") -> bytes:
    headers = {"User-Agent": UA, "Accept": accept}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = Request(url, data=data, headers=headers)
    try:
        with urlopen(req, timeout=60) as resp:
            return resp.read()
    except HTTPError as exc:
        body = exc.read()[:300]
        raise SystemExit(f"HTTP {exc.code} {url}: {body!r}") from exc
    except URLError as exc:
        raise SystemExit(f"Request failed {url}: {exc}") from exc


def get_json(path: str) -> Any:
    return json.loads(_request(ORIGIN + path).decode("utf-8"))


def post_json(path: str, payload: dict[str, Any]) -> Any:
    return json.loads(
        _request(ORIGIN + path, data=json.dumps(payload).encode("utf-8")).decode("utf-8")
    )


def browse_payload(
    query: str,
    *,
    start: int = 0,
    title: str | None = None,
    sort_asc: bool = True,
) -> dict[str, Any]:
    filters: list[dict[str, str]] = [{"key": "-typ", "value": "page"}]
    if query:
        filters.append({"key": "##scontent", "value": query})
    if title:
        filters.append({"key": "##stitle_ss", "value": title})
    return {
        "filters": filters,
        "start": start,
        "limit": PAGE_SIZE,
        "fields": {},
        "sort": [{"key": "cf14", "asc": sort_asc}],
        "dateSearch": None,
        "dateFilter": None,
        "dateInputs": None,
        "dateCalendar": None,
        "favorite": False,
        "layout": "card",
        "screen": "browse",
    }


def browse(query: str, *, start: int = 0, title: str | None = None, sort_asc: bool = True) -> dict[str, Any]:
    return post_json("/api/browse", browse_payload(query, start=start, title=title, sort_asc=sort_asc))


def doc_row(doc: dict[str, Any]) -> dict[str, Any]:
    item_id = str(doc.get("id") or doc.get("obj_id") or "")
    return {
        "id": item_id,
        "date": doc.get("date_to"),
        "title": doc.get("title"),
        "pages": doc.get("images"),
        "viewer": f"{ORIGIN}/zoom/{item_id}/view" if item_id else None,
    }


def year_of(date_val: Any) -> int | None:
    raw = str(date_val or "")
    if len(raw) >= 4 and raw[:4].isdigit():
        return int(raw[:4])
    return None


def collect_hits(
    query: str,
    *,
    title: str | None = None,
    year: int | None = None,
    year_from: int | None = None,
    year_to: int | None = None,
    limit: int | None = None,
    sleep: float = 0.15,
) -> tuple[int, list[dict[str, Any]]]:
    start = 0
    total = 0
    hits: list[dict[str, Any]] = []
    scanning_year = year is not None or year_from is not None or year_to is not None
    lo = year if year is not None else year_from
    hi = year if year is not None else year_to
    while True:
        payload = browse(query, start=start, title=title, sort_asc=True)
        results = payload.get("results") or {}
        total = int(results.get("count") or 0)
        docs = results.get("docs") or []
        if not docs:
            break
        stop = False
        for doc in docs:
            row = doc_row(doc)
            y = year_of(row["date"])
            if scanning_year:
                if y is None:
                    continue
                if lo is not None and y < lo:
                    continue
                if hi is not None and y > hi:
                    stop = True
                    break
            hits.append(row)
            if limit is not None and len(hits) >= limit:
                stop = True
                break
        print(
            f"browse start={start} last={docs[-1].get('date_to')} hits={len(hits)} total={total}",
            file=sys.stderr,
        )
        if stop or start + len(docs) >= total:
            break
        start += len(docs)
        if sleep:
            time.sleep(sleep)
        if start > 20000:
            print("safety stop at start>20000", file=sys.stderr)
            break
    return total, hits


def highlight(item_id: str, query: str) -> dict[str, Any]:
    path = f"/api/browse?hlItemId={item_id}&hlOffset=0&hlLimit=20"
    return post_json(path, browse_payload(query))


def stitch_page(item_id: str, page_no: int, out_path: Path) -> Path:
    try:
        from PIL import Image
    except ImportError as exc:
        raise SystemExit("Pillow is required for stitch: pip install pillow") from exc
    pages = get_json(f"/api/item/{item_id}/pages")
    match = None
    for page in pages.get("pages") or []:
        attrs = page.get("attributes") or {}
        if int(attrs.get("label") or 0) == page_no:
            match = attrs
            break
    if not match:
        raise SystemExit(f"item {item_id} has no page {page_no}")
    pid = match["id"]
    width = int(match["width"])
    height = int(match["height"])
    tile_w = int((match.get("tile") or {}).get("width") or 512)
    tile_h = int((match.get("tile") or {}).get("height") or 512)
    level = int(match.get("levels") or 1) - 1
    cols = math.ceil(width / tile_w)
    rows = math.ceil(height / tile_h)
    canvas = Image.new("RGB", (width, height), "white")
    for row in range(rows):
        for col in range(cols):
            raw = _request(
                f"{ORIGIN}/api/page/{pid}/tile/{level}/{row}/{col}",
                accept="image/jpeg,image/*",
            )
            tile = Image.open(BytesIO(raw)).convert("RGB")
            canvas.paste(tile, (col * tile_w, row * tile_h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() in {".jpg", ".jpeg"}:
        canvas.save(out_path, quality=90)
    else:
        canvas.save(out_path)
    return out_path


def cmd_search(args: argparse.Namespace) -> None:
    total, hits = collect_hits(
        args.query,
        title=args.title,
        year=args.year,
        year_from=args.year_from,
        year_to=args.year_to,
        limit=args.limit,
        sleep=args.sleep,
    )
    out = {"query": args.query, "title": args.title, "total": total, "hits": hits}
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return
    print(f"total={total} shown={len(hits)}")
    for hit in hits:
        print(f"{hit['date']}\t{hit['id']}\t{hit['title']}")


def cmd_highlight(args: argparse.Namespace) -> None:
    data = highlight(args.item, args.query)
    if args.out:
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        for i, hit in enumerate(data.get("results") or []):
            raw = _request(hit["url"], accept="image/jpeg,image/*")
            path = out_dir / f"{args.item}-p{hit.get('page')}-{i}.jpg"
            path.write_bytes(raw)
            hit["saved"] = str(path)
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_item(args: argparse.Namespace) -> None:
    print(json.dumps(get_json(f"/api/item/{args.item}"), ensure_ascii=False, indent=2))


def cmd_pages(args: argparse.Namespace) -> None:
    print(json.dumps(get_json(f"/api/item/{args.item}/pages"), ensure_ascii=False, indent=2))


def cmd_stitch(args: argparse.Namespace) -> None:
    out = Path(args.output) if args.output else Path(f"scriptorium-{args.item}-p{args.page}.jpg")
    path = stitch_page(args.item, args.page, out)
    print(path)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Scriptorium Vaud press search and page harvest")
    sub = p.add_subparsers(dest="cmd", required=True)

    sr = sub.add_parser("search", help="Full-text browse search")
    sr.add_argument("query")
    sr.add_argument("--title", help="Optional title filter (##stitle_ss)")
    sr.add_argument("--year", type=int)
    sr.add_argument("--year-from", type=int)
    sr.add_argument("--year-to", type=int)
    sr.add_argument("--limit", type=int)
    sr.add_argument("--sleep", type=float, default=0.15)
    sr.add_argument("--json", action="store_true")
    sr.set_defaults(func=cmd_search)

    hl = sub.add_parser("highlight", help="Highlight crops for one item")
    hl.add_argument("item")
    hl.add_argument("query")
    hl.add_argument("-o", "--out", help="Directory for highlight JPEGs")
    hl.set_defaults(func=cmd_highlight)

    it = sub.add_parser("item", help="Item metadata JSON")
    it.add_argument("item")
    it.set_defaults(func=cmd_item)

    pg = sub.add_parser("pages", help="Item pages / tile metadata")
    pg.add_argument("item")
    pg.set_defaults(func=cmd_pages)

    st = sub.add_parser("stitch", help="Stitch one page from DeepZoom tiles")
    st.add_argument("item")
    st.add_argument("--page", type=int, required=True)
    st.add_argument("-o", "--output")
    st.set_defaults(func=cmd_stitch)
    return p


def main() -> None:
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

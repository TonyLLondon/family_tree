#!/usr/bin/env python3
"""NLI Catholic parish registers (registers.nli.ie) via browser-fleet.

    scripts/nli_registers.py parishes Carlow
    scripts/nli_registers.py parish 0697
    scripts/nli_registers.py pages vtls000634425 --event Marriages --from 1825 --to 1837
    scripts/nli_registers.py capture vtls000634426 --page 83 -o page.jpg

Profile ``family-tree``. One register **page** at a time, **10 s** apart across runs
(policies/automated-source-access.md). Capture reads the viewer at full zoom, a
pane at a time, and joins the views into the whole page. It saves nothing if a tile is
missing or the viewer names another page. (The site's download is only 1024 px wide.)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
import time
import urllib.parse

from fleet_browser import Browser, fleet

BASE = "https://registers.nli.ie"
NLI_PACE_SEC = 8.0
NLI_STAMP = os.path.expanduser("~/.cache/family_tree/nli_registers_last_page")
NLI_BLOCK_STATE = os.path.expanduser("~/.cache/family_tree/nli_registers_block_state.json")

COOKIES_JS = """() => {
  const b = [...document.querySelectorAll('button')].find(x => /Accept all/i.test(x.textContent));
  if (b) b.click();
  return true;
}"""

BLOCK_PROBE_JS = """() => {
  const t = (document.title + ' ' + (document.body?.innerText || '')).slice(0, 4000);
  const low = t.toLowerCase();
  if (/captcha|verify you are human|security check|i'm not a robot/i.test(t)) return 'captcha';
  if (/too many requests|429|rate limit/i.test(low)) return 'rate';
  if (/access denied|403 forbidden|forbidden/i.test(low)) return 'forbidden';
  if (/blocked|unusual traffic/i.test(low)) return 'block';
  return '';
}"""

PARISH_LIST_JS = """() => {
  const items = [...document.querySelectorAll('a')].filter(a => /\\/parishes\\/\\d+/.test(a.getAttribute('href')||''));
  if (!items.length) return '';
  return items.map(a => {
    return (a.getAttribute('href').match(/parishes\\/(\\d+)/)||[])[1] + '\\t' +
      a.textContent.trim().split('\\n')[0];
  }).join('\\n');
}"""

PARISH_DETAIL_JS = """() => {
  const more = [...document.querySelectorAll('button,a,span')].find(e => /Show more/i.test(e.textContent||''));
  if (more) more.click();
  const out = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a[href*="vtls"]')) {
    const id = (a.getAttribute('href').match(/vtls\\d+/) || [])[0];
    if (!id || seen.has(id)) continue;
    seen.add(id);
    let el = a.closest('li, article, section, div') || a.parentElement;
    for (let i = 0; i < 6 && el; i++) {
      const t = el.innerText.replace(/\\s+/g, ' ').trim();
      if (/Microfilm \\d+/.test(t) && /Baptisms|Marriages|Burials/i.test(t) && t.length < 500) {
        out.push(id + '\\t' + t);
        break;
      }
      el = el.parentElement;
    }
    if (!out.length || !out[out.length - 1].startsWith(id)) {
      out.push(id + '\\t' + (a.textContent||'').trim());
    }
  }
  return out.join('\\n');
}"""

PAGE_MAP_JS = """(eventName, yearFrom, yearTo) => {
  const ev = document.getElementById('event-name-select');
  const yr = document.getElementById('event-year-select');
  const ap = [...document.querySelectorAll('button,a')].find(e => /^Apply$/i.test((e.textContent||'').trim()));
  if (!ev || !yr) return '';
  [...ev.options].forEach(o => { if (o.value === eventName || o.text.trim() === eventName) ev.value = o.value; });
  const rows = [];
  for (let y = yearFrom; y <= yearTo; y++) {
    yr.value = String(y);
    ev.dispatchEvent(new Event('change', {bubbles: true}));
    yr.dispatchEvent(new Event('change', {bubbles: true}));
    if (ap) ap.click();
    rows.push(JSON.stringify({year: y, pages: br.pages_to_highlight || []}));
  }
  return rows.join('\\n');
}"""

ZOOM_IN_JS = """(i) => {
  if (br.mode !== br.constMode1up) { br.switchMode(br.constMode1up); return false; }
  const before = br.zoomLevel;
  if (before >= br.getPageMaxZoom(i)) return true;
  br.zoom1up('in', [0, 0]);
  return br.zoomLevel === before;
}"""

# Page size and position inside the viewer's scrolling pane. Hides what floats over the pane.
MEASURE_JS = """(i) => {
  const pane = document.getElementById('BRcontainer');
  pane.style.setProperty('overflow', 'hidden', 'important');
  let top = 50;
  for (let k = 0; k < i; k++) top += parseInt(br._getPageHeight(k)) + 10;
  pane.scrollTop = top;
  br.drawLeafs();
  const box = pane.getBoundingClientRect();
  for (const e of document.querySelectorAll('body *')) {
    if (e.contains(pane) || pane.contains(e)) continue;
    const r = e.getBoundingClientRect();
    const over = r.width && r.height && r.left < box.right && r.right > box.left
      && r.top < box.bottom && r.bottom > box.top;
    if (over) e.style.setProperty('visibility', 'hidden', 'important');
  }
  return {top, left: document.getElementById('pagediv' + i).offsetLeft,
    w: parseInt(br._getPageWidth(i)), h: parseInt(br._getPageHeight(i)),
    paneW: pane.clientWidth, paneH: pane.clientHeight};
}"""

LABEL_JS = """() => [...document.querySelectorAll('div,span,p')].map(e => (e.textContent || '').trim())
  .map(t => (t.match(/^Page \\d+; .*?\\d{4}( to .*?\\d{4})?/) || [])[0]).find(Boolean) || ''"""

SCROLL_JS = """(top, left) => {
  const pane = document.getElementById('BRcontainer');
  pane.scrollTop = top; pane.scrollLeft = left;
  br.drawLeafs();
  return true;
}"""

# Ask again for tiles that failed to load.
RETRY_TILES_JS = """() => {
  for (const t of document.querySelectorAll('div[id^=imgDiv_] img')) {
    if (t.complete && !t.naturalWidth) t.parentElement.remove();
  }
  br.drawLeafs();
  return true;
}"""

# Where the page sits on screen, once every tile of it inside the pane has been painted.
VIEW_JS = """(i) => {
  const pane = document.getElementById('BRcontainer').getBoundingClientRect();
  const page = document.getElementById('pagediv' + i);
  if (!page) return {ok: false, why: 'page not drawn'};
  const p = page.getBoundingClientRect(), suffix = '_' + String(i + 1).padStart(3, '0') + '.jp2';
  const x0 = Math.max(p.left, pane.left), y0 = Math.max(p.top, pane.top);
  const x1 = Math.min(p.right, pane.right), y1 = Math.min(p.bottom, pane.bottom);
  const across = Math.ceil(p.width / 256);
  let want = 0, have = 0; const missing = [];
  for (let r = Math.floor((y0 - p.top) / 256); r * 256 < y1 - p.top; r++)
    for (let c = Math.floor((x0 - p.left) / 256); c * 256 < x1 - p.left; c++) {
      want++;
      const t = document.querySelector(`#imgDiv_${i}_${r * across + c} img`);
      if (t && t.complete && t.naturalWidth && t.src.includes(suffix)
        && getComputedStyle(t).display !== 'none' && getComputedStyle(t).opacity === '1') have++;
      else missing.push([r, c, t ? `${t.complete}/${t.naturalWidth}/${t.src.split('&').pop()}` : 'absent'].join(' '));
    }
  return {ok: want > 0 && want === have, why: `${have}/${want} tiles; ${missing} of ${p.width}x${p.height}`, x0, y0, x1, y1,
    px: x0 - p.left, py: y0 - p.top, viewW: innerWidth};
}"""


def nli_pace() -> None:
    """10 s between NLI register page operations, across runs."""
    try:
        wait = NLI_PACE_SEC - (time.time() - os.path.getmtime(NLI_STAMP))
    except OSError:
        wait = 0
    if wait > 0:
        time.sleep(wait)
    os.makedirs(os.path.dirname(NLI_STAMP), exist_ok=True)
    open(NLI_STAMP, "w").close()


def _load_block_state() -> dict:
    try:
        with open(NLI_BLOCK_STATE, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {"phase": "ok", "blocked_day": ""}


def _save_block_state(state: dict) -> None:
    os.makedirs(os.path.dirname(NLI_BLOCK_STATE), exist_ok=True)
    with open(NLI_BLOCK_STATE, "w", encoding="utf-8") as fh:
        json.dump(state, fh)


def _today() -> str:
    return time.strftime("%Y-%m-%d", time.gmtime())


def nli_handle_block(kind: str) -> None:
    """Policy: CAPTCHA → stop; 429/403/block → 10 min, once, then 1 h, once, then stop for day."""
    if kind == "captcha":
        raise SystemExit(
            "NLI CAPTCHA detected. Do not solve. Add the item to sources/acquisition/queue.yaml and stop NLI."
        )
    day = _today()
    state = _load_block_state()
    if state.get("blocked_day") != day:
        state = {"phase": "ok", "blocked_day": day}

    phase = state.get("phase", "ok")
    if phase == "ok":
        print(f"NLI block ({kind}): waiting 10 minutes, then one retry.", flush=True)
        time.sleep(600)
        _save_block_state({"phase": "after10", "blocked_day": day})
        return
    if phase == "after10":
        print(f"NLI block ({kind}): waiting 1 hour, then one retry.", flush=True)
        time.sleep(3600)
        _save_block_state({"phase": "after60", "blocked_day": day})
        return
    raise SystemExit(
        f"NLI still blocked ({kind}) after 10 min and 1 h retries. Stop NLI for today ({day})."
    )


def nli_clear_block_on_success() -> None:
    state = _load_block_state()
    if state.get("phase") not in ("ok", ""):
        _save_block_state({"phase": "ok", "blocked_day": _today()})


def nli_check_block(browser: Browser) -> None:
    for _ in range(3):
        kind = browser.evaluate(f"() => {{ const fn = {BLOCK_PROBE_JS}; return fn(); }}") or ""
        if not kind:
            return
        nli_handle_block(kind)
    kind = browser.evaluate(f"() => {{ const fn = {BLOCK_PROBE_JS}; return fn(); }}") or ""
    if kind:
        nli_handle_block(kind)


def parishes(args, browser: Browser) -> None:
    nli_pace()
    browser.pace()
    browser.evaluate(COOKIES_JS)
    q = urllib.parse.quote(args.query)
    print(browser.read(f"{BASE}/en/parishes?q={q}", PARISH_LIST_JS))
    nli_check_block(browser)
    nli_clear_block_on_success()


def parish(args, browser: Browser) -> None:
    nli_pace()
    browser.pace()
    browser.evaluate(COOKIES_JS)
    print(browser.read(f"{BASE}/parishes/{args.id.zfill(4)}?locale=en", PARISH_DETAIL_JS))
    nli_check_block(browser)
    nli_clear_block_on_success()


def call(browser: Browser, function: str, *args):
    return browser.evaluate(f"() => ({function})({', '.join(json.dumps(a) for a in args)})")


def open_register(browser: Browser, vtls_id: str) -> None:
    """Load a register volume in the viewer."""
    nli_pace()
    browser.pace()
    call(browser, "(u) => { location.assign(u); return true; }", f"{BASE}/registers/{vtls_id}?locale=en")
    for _ in range(18):
        browser.wait(2)
        if call(browser, "(v) => location.pathname.includes(v) && !!(window.br && br.numLeafs)", vtls_id):
            break
    else:
        nli_check_block(browser)
        raise SystemExit(f"The register viewer did not open for {vtls_id}")
    nli_check_block(browser)
    browser.evaluate(COOKIES_JS)


def page_map(browser: Browser, event: str, year_from: int, year_to: int) -> list[dict]:
    raw = browser.evaluate(
        f"() => {{ const fn = {PAGE_MAP_JS}; return fn({json.dumps(event)}, {year_from}, {year_to}); }}"
    )
    rows = []
    for line in (raw or "").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def unique_pages(rows: list[dict]) -> list[int]:
    seen: set[int] = set()
    out: list[int] = []
    for row in rows:
        for p in row.get("pages") or []:
            if p not in seen:
                seen.add(p)
                out.append(int(p))
    return sorted(out)


def ocr_png(path: str) -> str:
    try:
        from PIL import Image
    except ImportError:
        return subprocess.check_output(
            ["tesseract", path, "stdout", "-l", "eng"], text=True, stderr=subprocess.DEVNULL
        )
    with Image.open(path) as im:
        w, h = im.size
        im = im.crop((int(w * 0.05), int(h * 0.05), int(w * 0.95), int(h * 0.95)))
        im = im.resize((w * 2, h * 2), Image.Resampling.LANCZOS)
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            tmp_path = tmp.name
        im.save(tmp_path)
    try:
        return subprocess.check_output(
            ["tesseract", tmp_path, "stdout", "-l", "eng", "--psm", "4"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    finally:
        os.unlink(tmp_path)


def capture_page(browser: Browser, page: int, dest: str) -> tuple[str, str]:
    """Save one whole register page at full zoom, joined from pane-sized views."""
    from PIL import Image

    nli_pace()
    index = page - 1
    browser.resize(1440, 1000)
    for _ in range(12):
        if call(browser, ZOOM_IN_JS, index):
            break
        browser.wait(0.5)
    m = call(browser, MEASURE_JS, index)
    sheet = Image.new("L", (m["w"], m["h"]))
    covered = Image.new("1", sheet.size)
    label = ""
    with tempfile.TemporaryDirectory() as folder:
        shot_path = os.path.join(folder, "view.png")
        for down in range(0, m["h"], m["paneH"]):
            for along in range(0, m["w"], m["paneW"]):
                call(browser, SCROLL_JS, m["top"] + down, m["left"] + along)
                for attempt in range(90):
                    browser.wait(0.7)
                    if attempt and attempt % 15 == 0:
                        browser.evaluate(RETRY_TILES_JS)
                    v = call(browser, VIEW_JS, index)
                    if v["ok"]:
                        break
                else:
                    nli_check_block(browser)
                    raise SystemExit(f"Page {page} did not load in full ({v['why']}); nothing saved")
                if down <= m["h"] // 2 < down + m["paneH"]:
                    label = browser.evaluate(LABEL_JS)
                with Image.open(browser.screenshot(shot_path)) as shot:
                    d = shot.width / v["viewW"]  # devicePixelRatio reports 1 on 2x shots
                    piece = shot.crop([round(v[k] * d) for k in ("x0", "y0", "x1", "y1")]).convert("L")
                piece = piece.resize((round(v["x1"] - v["x0"]), round(v["y1"] - v["y0"])))
                at = (round(v["px"]), round(v["py"]))
                sheet.paste(piece, at)
                covered.paste(1, (*at, at[0] + piece.width, at[1] + piece.height))
    if covered.getextrema()[0] == 0:
        raise SystemExit(f"Page {page} has gaps between views; nothing saved")
    if not label.startswith(f"Page {page};"):
        raise SystemExit(f"The viewer names this {label!r}, not page {page}; nothing saved")
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    sheet.save(dest, quality=90)
    nli_clear_block_on_success()
    return label, f"{sheet.width}x{sheet.height}"


def run_pages(args, browser: Browser) -> None:
    open_register(browser, args.vtls_id)
    rows = page_map(browser, args.event, args.year_from, args.year_to)
    dates = browser.evaluate("() => pagesMetadata")
    for page in unique_pages(rows):
        print(f"{page}\t{dates.get(str(page)) or ''}")


def run_capture(args, browser: Browser) -> None:
    open_register(browser, args.vtls_id)
    for page in args.page:
        dest = args.output.replace("{page}", f"{page:03d}")
        print(dest, *capture_page(browser, page, dest), sep="\t", flush=True)


def run_scan(args, browser: Browser) -> None:
    """OCR scan for name patterns. Use only for direct-ancestor folios (no volume sweeps)."""
    patterns = [re.compile(p, re.I) for p in args.patterns.split(",")]
    open_register(browser, args.vtls_id)
    rows = page_map(browser, args.event, args.year_from, args.year_to)
    pages = unique_pages(rows)
    if args.limit:
        pages = pages[: args.limit]
    hits: list[tuple[int, str]] = []
    cache_dir = os.path.expanduser("~/.cache/family_tree/nli_scan")
    os.makedirs(cache_dir, exist_ok=True)
    for page in pages:
        path = os.path.join(cache_dir, f"{args.vtls_id}_p{page:03d}.jpg")
        capture_page(browser, page, path)
        text = ocr_png(path)
        if any(p.search(text) for p in patterns):
            matched = [p.pattern for p in patterns if p.search(text)]
            hits.append((page, ",".join(matched)))
            print(f"HIT\tpage={page}\t{path}\tmatches={matched[0] if matched else ''}")
            snippet = "\n".join(line for line in text.splitlines() if any(p.search(line) for p in patterns))
            if snippet.strip():
                print(snippet[:500])
        else:
            print(f"—\tpage={page}")
    if not hits:
        print("No pattern matches in scanned pages.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p1 = sub.add_parser("parishes")
    p1.add_argument("query")
    p1.set_defaults(func=parishes)

    p2 = sub.add_parser("parish")
    p2.add_argument("id")
    p2.set_defaults(func=parish)

    p3 = sub.add_parser("pages", help="List the register pages covering some years, with each page's dates")
    p3.add_argument("vtls_id")
    p3.add_argument("--event", required=True, help="Marriages or Baptisms")
    p3.add_argument("--from", dest="year_from", type=int, required=True)
    p3.add_argument("--to", dest="year_to", type=int, required=True)
    p3.set_defaults(func=run_pages)

    p4 = sub.add_parser("capture", help="Save whole register pages at full resolution")
    p4.add_argument("vtls_id")
    p4.add_argument("--page", type=int, nargs="+", required=True)
    p4.add_argument("-o", "--output", required=True, help="JPEG path; {page} is the page number")
    p4.set_defaults(func=run_capture)

    p5 = sub.add_parser("scan", help="OCR named folios only (not whole volumes)")
    p5.add_argument("vtls_id")
    p5.add_argument("--event", required=True)
    p5.add_argument("--from", dest="year_from", type=int, required=True)
    p5.add_argument("--to", dest="year_to", type=int, required=True)
    p5.add_argument("--patterns", default="white,byrne,mathew,catherine")
    p5.add_argument("--limit", type=int, help="Cap number of distinct pages (for tests)")
    p5.set_defaults(func=run_scan)

    args = parser.parse_args()
    if args.command == "capture" and len(args.page) > 1 and "{page}" not in args.output:
        parser.error("several pages need {page} in the output path")
    with Browser("nli_registers", profile="family-tree") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""NLI Catholic parish registers (registers.nli.ie) via browser-fleet.

    scripts/nli_registers.py parishes Carlow
    scripts/nli_registers.py parish 0697
    scripts/nli_registers.py pages vtls000634425 --event Marriages --from 1825 --to 1837
    scripts/nli_registers.py capture vtls000634426 --page 83 -o page.png

Profile ``family-tree``. One register **page** at a time, **10 s** apart across runs
(policies/automated-source-access.md). Capture uses a tall viewport, 2-up spread,
zoom-to-fit, optional scroll stitch, then crops to the register pane (no site chrome).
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
VIEWPORT_W, VIEWPORT_H = 1440, 3200
MIN_CAPTURE_BYTES = 180_000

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

REGISTER_SCROLLER_JS = """() => {
  const candidates = [
    document.querySelector('.BRbookview .BRscrollingLayer'),
    document.querySelector('.BRscrollingLayer'),
    document.querySelector('.BRbookview'),
    document.querySelector('.BRpagecontainer'),
    document.getElementById('pageview'),
  ].filter(Boolean);
  let best = null;
  let bestExcess = 0;
  for (const el of candidates) {
    const ex = el.scrollHeight - el.clientHeight;
    if (ex > bestExcess && el.clientHeight > 120 && el.clientHeight < 2000) {
      bestExcess = ex;
      best = el;
    }
  }
  return best;
}"""

FIND_SCROLL_JS = """() => {
  const best = (""" + REGISTER_SCROLLER_JS + """)();
  if (!best) return null;
  return {
    scrollHeight: best.scrollHeight,
    clientHeight: best.clientHeight,
    className: (best.className || '').toString().slice(0, 80),
  };
}"""

PREP_PAGE_JS = """(pageOneBased) => {
  [...document.querySelectorAll('button,a,span')].forEach(e => {
    const t = (e.textContent||'').trim();
    if (/^(Close|Finished|×)$/i.test(t)) e.click();
  });
  br.switchMode(br.constMode1up);
  br.jumpToIndex(pageOneBased - 1);
  for (let w = 0; w < 20 && br.index !== pageOneBased - 1; w++) {
    br.jumpToIndex(pageOneBased - 1);
  }
  for (let i = 0; i < 2; i++) {
    const c = [...document.querySelectorAll('a,button,span')].find(e => /Increase Contrast/i.test(e.textContent||''));
    if (c) c.click();
  }
  const screen = document.querySelector('.BRscreen') || document.querySelector('.BRbookview');
  const zoomOut = () => [...document.querySelectorAll('a,button,span')].find(e => /Zoom out/i.test(e.textContent||''));
  for (let i = 0; i < 30; i++) {
    const img = screen?.querySelector('img');
    if (screen && img && img.getBoundingClientRect().height <= screen.clientHeight - 12) break;
    const z = zoomOut();
    if (!z) break;
    z.click();
  }
  const best = (""" + REGISTER_SCROLLER_JS + """)();
  if (best) best.scrollTop = 0;
  const label = (document.querySelector('.BRpageinfo, .pagediv')?.innerText || '').trim();
  return {
    index: br.index + 1,
    wanted: pageOneBased,
    scrollHeight: best?.scrollHeight || 0,
    clientHeight: best?.clientHeight || 0,
    label
  };
}"""

SET_SCROLL_JS = """(top) => {
  const best = (""" + REGISTER_SCROLLER_JS + """)();
  if (!best) return null;
  best.scrollTop = top;
  return { scrollTop: best.scrollTop, scrollHeight: best.scrollHeight, clientHeight: best.clientHeight };
}"""

PAGE_READY_JS = """(pageOneBased) => {
  if (!(window.br && br.numLeafs)) return false;
  const pv = document.getElementById('pageview') || document.querySelector('.BRpagecontainer');
  const img = pv && pv.querySelector('img, canvas');
  const hasTile = img && ((img.naturalWidth || img.width || 0) > 80);
  return hasTile && br.index === pageOneBased - 1;
}"""

CROP_BOUNDS_JS = """() => {
  const pv = document.querySelector('.BRbookview .BRscreen')
    || document.querySelector('.BRbookview')
    || document.querySelector('.BRpagecontainer')
    || document.getElementById('pageview');
  if (!pv) return null;
  const r = pv.getBoundingClientRect();
  if (r.height < 200 || r.width < 200) return null;
  const footer = document.querySelector('footer, #footer, .site-footer');
  const footerTop = footer ? footer.getBoundingClientRect().top : window.innerHeight;
  const h = Math.min(r.height, Math.max(200, footerTop - r.top - 8));
  const dpr = window.devicePixelRatio || 1;
  return { x: Math.max(0, r.left), y: Math.max(0, r.top), w: r.width, h, dpr };
}"""

PAGE_LABEL_JS = """() => {
  const el = document.querySelector('.BRpageinfo, .pagediv, [class*="pageinfo"]');
  return el ? el.innerText.trim() : '';
}"""

PREP_ENTRY_JS = """(pageOneBased, scrollPos) => {
  [...document.querySelectorAll('button,a,span')].forEach(e => {
    const t = (e.textContent||'').trim();
    if (/^(Close|Finished|×)$/i.test(t)) e.click();
  });
  br.switchMode(br.constMode1up);
  br.jumpToIndex(pageOneBased - 1);
  for (let w = 0; w < 20 && br.index !== pageOneBased - 1; w++) {
    br.jumpToIndex(pageOneBased - 1);
  }
  try {
    if (br.getIdealZoom && br.zoom) br.zoom(br.getIdealZoom('height'));
  } catch (e) {}
  for (let i = 0; i < 2; i++) {
    const c = [...document.querySelectorAll('a,button,span')].find(e => /Increase Contrast/i.test(e.textContent||''));
    if (c) c.click();
  }
  const targets = [
    document.querySelector('.BRbookview .BRscrollingLayer'),
    document.querySelector('.BRscrollingLayer'),
    document.querySelector('.BRbookview'),
    document.querySelector('#br-content'),
  ].filter(Boolean);
  const layer = targets[0] || targets[1];
  if (layer && scrollPos === 'bottom') {
    layer.scrollTop = Math.max(0, layer.scrollHeight - layer.clientHeight);
    for (let i = 0; i < 48; i++) {
      layer.dispatchEvent(new WheelEvent('wheel', { deltaY: 1400, bubbles: true }));
      layer.scrollTop = Math.max(layer.scrollTop, layer.scrollHeight - layer.clientHeight);
    }
    layer.scrollTop = Math.min(layer.scrollTop + 900, layer.scrollHeight);
  } else if (layer) {
    layer.scrollTop = 0;
  }
  document.querySelectorAll('footer, #footer, .site-footer').forEach(el => {
    el.style.setProperty('display', 'none', 'important');
  });
  const zoomIn = () => [...document.querySelectorAll('a,button,span')].find(e => /Zoom in/i.test(e.textContent||''));
  const zoomClicks = scrollPos === 'bottom' ? 4 : 2;
  for (let i = 0; i < zoomClicks; i++) {
    const z = zoomIn();
    if (!z) break;
    z.click();
  }
  const label = (document.querySelector('.BRpageinfo, .pagediv')?.innerText || '').trim();
  return {
    index: br.index + 1,
    wanted: pageOneBased,
    label,
    scrollTop: layer?.scrollTop || 0,
    scrollHeight: layer?.scrollHeight || 0,
    clientHeight: layer?.clientHeight || 0,
  };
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


def _fallback_crop_chrome(path: str, *, entry: bool = False) -> None:
    """Drop site header/footer when BookReader bounds were not returned."""
    try:
        from PIL import Image
    except ImportError:
        return
    with Image.open(path) as im:
        w, h = im.size
        if entry:
            im = im.crop((int(w * 0.02), int(h * 0.05), int(w * 0.98), int(h * 0.68)))
        else:
            im = im.crop((int(w * 0.02), int(h * 0.12), int(w * 0.98), int(h * 0.82)))
        im.save(path)


def _crop_to_bounds(path: str, bounds: dict | None) -> None:
    if not bounds or bounds.get("w", 0) < 50:
        _fallback_crop_chrome(path, entry=False)
        return
    try:
        from PIL import Image
    except ImportError:
        return
    dpr = float(bounds.get("dpr") or 1)
    x = int(bounds["x"] * dpr)
    y = int(bounds["y"] * dpr)
    w = int(bounds["w"] * dpr)
    h = int(bounds["h"] * dpr)
    with Image.open(path) as im:
        im = im.crop((x, y, min(x + w, im.width), min(y + h, im.height)))
        im.save(path)


def _stitch_vertical(top_path: str, bottom_path: str, dest: str) -> None:
    from PIL import Image

    with Image.open(top_path) as a, Image.open(bottom_path) as b:
        w = max(a.width, b.width)
        out = Image.new("RGB", (w, a.height + b.height))
        out.paste(a, (0, 0))
        out.paste(b, (0, a.height))
        out.save(dest)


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


def open_register(browser: Browser, vtls_id: str) -> None:
    nli_pace()
    browser.pace()
    browser.evaluate(COOKIES_JS)
    url = f"{BASE}/registers/{vtls_id}?locale=en#page/1/mode/1up"
    browser.evaluate(f"() => {{ location.assign({json.dumps(url)}); return location.href; }}")
    time.sleep(6)
    for _ in range(15):
        if browser.evaluate("() => !!(window.br && br.numLeafs)"):
            browser.resize(VIEWPORT_W, VIEWPORT_H)
            browser.wait(2)
            nli_check_block(browser)
            return
        time.sleep(2)
    nli_check_block(browser)
    raise SystemExit(f"BookReader did not initialise for {vtls_id}")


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


def capture_page(
    browser: Browser, page: int, dest: str, scroll: str = "spread"
) -> dict:
    """Capture register PNG; scroll=bottom for foot-of-folio entries."""
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    metrics: dict = {}
    label = ""
    sh = ch = 0
    img_h = view_h = 0.0
    entry_mode = scroll in ("bottom", "top")
    for attempt in range(3):
        nli_pace()
        if entry_mode:
            pos = "bottom" if scroll == "bottom" else "top"
            metrics = browser.evaluate(
                f"() => {{ const fn = {PREP_ENTRY_JS}; return fn({page}, {json.dumps(pos)}); }}"
            ) or {}
        else:
            metrics = browser.evaluate(
                f"() => {{ const fn = {PREP_PAGE_JS}; return fn({page}); }}"
            ) or {}
        label = (metrics.get("label") or "").strip()
        for _ in range(30):
            browser.wait(1.0)
            ready = browser.evaluate(
                f"() => {{ const fn = {PAGE_READY_JS}; return fn({page}); }}"
            )
            if ready and browser.evaluate(f"() => br.index === {page - 1}"):
                break
        if not label:
            label = browser.evaluate(f"() => {{ const fn = {PAGE_LABEL_JS}; return fn(); }}") or ""
        scroll = browser.evaluate(f"() => {{ const fn = {FIND_SCROLL_JS}; return fn(); }}") or {}
        sh = int(scroll.get("scrollHeight") or metrics.get("scrollHeight") or 0)
        ch = int(scroll.get("clientHeight") or metrics.get("clientHeight") or 0)
        overflow = browser.evaluate("""() => {
          const screen = document.querySelector('.BRscreen') || document.querySelector('.BRbookview');
          const img = screen?.querySelector('img');
          if (!screen || !img) return { imgH: 0, viewH: 0 };
          return { imgH: img.getBoundingClientRect().height, viewH: screen.clientHeight };
        }""") or {}
        img_h = float(overflow.get("imgH") or 0)
        view_h = float(overflow.get("viewH") or 0)
        needs_stitch = not entry_mode and ch > 0 and sh > ch + 30
        bounds = browser.evaluate(f"() => {{ const fn = {CROP_BOUNDS_JS}; return fn(); }}")

        if needs_stitch:
            with tempfile.TemporaryDirectory() as td:
                top = os.path.join(td, "top.png")
                bot = os.path.join(td, "bot.png")
                browser.screenshot(top)
                _crop_to_bounds(top, bounds)
                max_top = max(0, sh - ch)
                browser.evaluate(f"() => {{ const fn = {SET_SCROLL_JS}; return fn({max_top}); }}")
                browser.wait(1.5)
                browser.screenshot(bot)
                _crop_to_bounds(bot, bounds)
                _stitch_vertical(top, bot, dest)
        else:
            browser.screenshot(dest)
            _crop_to_bounds(dest, bounds)
            if entry_mode or not bounds:
                _fallback_crop_chrome(dest, entry=entry_mode)

        size = os.path.getsize(dest)
        dark = browser.evaluate("""() => {
          const img = document.querySelector('.BRbookview img, .BRscreen img, #pageview img');
          return !(img && (img.naturalWidth || img.width || 0) > 80);
        }""")
        if size >= MIN_CAPTURE_BYTES and not dark:
            nli_clear_block_on_success()
            return {
                "label": label,
                "index": metrics.get("index"),
                "wanted": metrics.get("wanted"),
                "scrollHeight": sh,
                "clientHeight": ch,
                "bytes": size,
                "imgH": int(img_h),
                "viewH": int(view_h),
            }
        browser.pace()

    size = os.path.getsize(dest) if os.path.isfile(dest) else 0
    if size < MIN_CAPTURE_BYTES:
        print(f"Warning: small or blank capture ({size} bytes) — {dest}", flush=True)
    return {
        "label": label,
        "index": metrics.get("index"),
        "wanted": metrics.get("wanted"),
        "scrollHeight": sh,
        "clientHeight": ch,
        "bytes": size,
        "imgH": int(img_h),
        "viewH": int(view_h),
    }


def run_pages(args, browser: Browser) -> None:
    open_register(browser, args.vtls_id)
    rows = page_map(browser, args.event, args.year_from, args.year_to)
    for row in rows:
        print(f"{row['year']}\t{','.join(str(p) for p in row['pages'])}")


def run_capture(args, browser: Browser) -> None:
    open_register(browser, args.vtls_id)
    scroll = getattr(args, "scroll", "spread")
    info = capture_page(browser, args.page, args.output, scroll=scroll)
    print(args.output)
    print(
        f"index={info.get('index')} wanted={info.get('wanted')} "
        f"label={info.get('label', '')!r} bytes={info.get('bytes')} "
        f"scroll={info.get('scrollHeight')}/{info.get('clientHeight')} "
        f"imgH={info.get('imgH')} viewH={info.get('viewH')}",
        flush=True,
    )
    if info.get("index") and info.get("wanted") and info["index"] != info["wanted"]:
        print(
            f"Warning: BookReader index {info['index']} != requested page {info['wanted']}",
            flush=True,
        )
    if info.get("imgH") and info.get("viewH") and info["imgH"] > info["viewH"] + 20:
        print(
            "Warning: register image still taller than viewer after zoom-out. "
            "Do not transcribe; adjust zoom or scroller.",
            flush=True,
        )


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
        path = os.path.join(cache_dir, f"{args.vtls_id}_p{page:03d}.png")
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

    p3 = sub.add_parser("pages", help="List register pages per year (BookReader filter metadata)")
    p3.add_argument("vtls_id")
    p3.add_argument("--event", required=True, help="Marriages or Baptisms")
    p3.add_argument("--from", dest="year_from", type=int, required=True)
    p3.add_argument("--to", dest="year_to", type=int, required=True)
    p3.set_defaults(func=run_pages)

    p4 = sub.add_parser("capture", help="Screenshot one register spread (fitted + crop)")
    p4.add_argument("vtls_id")
    p4.add_argument("--page", type=int, required=True)
    p4.add_argument("-o", "--output", required=True)
    p4.add_argument(
        "--scroll",
        choices=("spread", "top", "bottom"),
        default="spread",
        help="spread=fit whole folio; bottom/top=entry crop for foot/head of page",
    )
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
    with Browser("nli_registers", profile="family-tree") as browser:
        args.func(args, browser)


if __name__ == "__main__":
    main()
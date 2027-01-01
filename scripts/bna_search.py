#!/usr/bin/env python3
"""British Newspaper Archive — search index (britishnewspaperarchive.com).

London and UK local papers; paid subscription is required for page images.
Plain ``curl`` usually gets a Cloudflare security-check page; browser-fleet profile
``bna`` often reaches the live site, but the interstitial is intermittent — run
``check`` if searches fail.

    .venv/bin/python scripts/bna_search.py check
    .venv/bin/python scripts/bna_search.py search Knecht --from 1855-01-01 --to 1907-12-31
    .venv/bin/python scripts/bna_search.py search Knecht --newspaper "Islington Gazette" --page 2
    .venv/bin/python scripts/bna_search.py viewer BL/0000843/18690313/029

The ``publication=`` query parameter is **ignored** by the site (30 Dec 2026). With
``--newspaper`` or ``--place``, the script opens the filter drawer and fills
``#publication-title`` or ``#publication-place`` (same UI as “Title / Place of
publication”), then applies the filter. MUI publication autocomplete often does not
run under CDP (no suggestion list); then ``--newspaper`` falls back to keeping only
hits on the current results page whose text matches the title.

Policy: policies/automated-source-access.md. Finding aid only — short index lines
for vault notes, not bulk article text.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from urllib.parse import quote, quote_plus, urlencode

import fleet_browser
import fleet_challenges
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0

HOST = "www.britishnewspaperarchive.com"
BASE = f"https://{HOST}"
WAIT_RESULTS_SEC = 25
WAIT_FILTER_SEC = 18

SUBSCRIPTION_NOTE = (
    "Note: BNA is a subscription service. Search hits may list without login; "
    "opening the viewer usually requires an active account."
)

JS_DISMISS_COOKIES = """() => {
  document.getElementById('onetrust-reject-all-handler')?.click();
  document.getElementById('onetrust-accept-btn-handler')?.click();
  document.querySelector('#onetrust-pc-sdk .ot-pc-close-handler')?.click();
  return true;
}"""

JS_PAGE_GUARD = """() => {
  const t = (document.body && document.body.innerText) || '';
  if (/SECURITY CHECK|review the security of your connection/i.test(t)) {
    return 'REFUSAL: Cloudflare security check (no cf_clearance on this profile).';
  }
  for (const m of ['Just a moment', 'you have been blocked', 'Access denied', 'Too Many Requests']) {
    if (t.includes(m)) return 'REFUSAL: ' + t.slice(0, 400);
  }
  return '';
}"""

JS_READ_SEARCH = """() => {
  const t = (document.body && document.body.innerText) || '';
  if (/SECURITY CHECK|review the security of your connection/i.test(t)) {
    return 'REFUSAL: Cloudflare security check.';
  }
  if (/Just a moment|you have been blocked|Access denied/i.test(t)) {
    return 'REFUSAL: ' + t.slice(0, 400);
  }
  const count = t.match(/\\d+–\\d+ of ([\\d,]+) results/i) || t.match(/([\\d,]+)\\s+results?/i);
  const hasResults = !!count || /no results found/i.test(t);
  if (!hasResults && /start your free trial|subscribe to view/i.test(t)) {
    return 'LOGIN: Subscription required before search results are shown.';
  }
  let out = count ? count[0] : (/no results found/i.test(t) ? '0 results' : 'Results page (count not parsed)');
  const dateRe = /^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),\\s+\\d{1,2}\\s+\\w+\\s+\\d{4}$/m;
  const paperRe = /^(.+?)\\s*\\(Page\\s+(\\d+)\\)\\s*$/m;
  const links = [...document.querySelectorAll('a[href*="image-viewer"]')];
  const lines = [];
  const seen = new Set();
  for (const a of links) {
    if (seen.has(a.href)) continue;
    seen.add(a.href);
    let node = a.parentElement;
    let block = '';
    for (let i = 0; i < 12 && node; i++) {
      const txt = (node.innerText || '').trim();
      if (txt.length > 80 && txt.length < 2500 && /Page \\d+/.test(txt)) {
        block = txt;
        break;
      }
      node = node.parentElement;
    }
    if (!block) block = (a.innerText || '').trim();
    const parts = block.split('\\n').map(s => s.trim()).filter(Boolean);
    let date = '', paper = '', page = '', place = '';
    const mUrl = a.href.match(/page=(\\d+)/i);
    if (mUrl) page = mUrl[1];
    for (let i = 0; i < parts.length; i++) {
      if (dateRe.test(parts[i])) date = parts[i];
      const pm = parts[i].match(paperRe);
      if (pm) {
        paper = pm[1].trim();
        page = page || pm[2];
      }
      if (/England|Scotland|Wales|Ireland|London,/.test(parts[i]) && parts[i].length < 120) {
        place = parts[i];
      }
    }
    const snippet = parts[0]?.replace(/\\s+/g, ' ').slice(0, 160) || '';
    const head = [date, paper && paper + (page ? ' p.' + page : ''), place].filter(Boolean).join(' | ');
    lines.push((head ? head + '\\n  ' : '') + snippet + '\\n  ' + a.href);
    if (lines.length >= 25) break;
  }
  if (lines.length) out += '\\n\\n' + lines.join('\\n\\n');
  else if (/no results found/i.test(t) || /–0 of 0 results|\\d+–\\d+ of 0 results/i.test(t)) {
    out = '0 results';
  } else if (hasResults && /Search results/i.test(t)) {
    const i = t.indexOf('Search results');
    out += '\\n' + t.slice(i, i + 1800).trim();
  }
  return out + '\\nURL: ' + location.href;
}"""

JS_CLOSE_FILTER_DRAWER = """() => {
  document.querySelector('[data-testid="close-drawer"], button[aria-label="Close"]')?.click();
  const done = [...document.querySelectorAll('button')].find(
    e => /^Done$/i.test((e.innerText || '').trim())
  );
  if (done) done.click();
  return true;
}"""

JS_OPEN_FILTER = """(kind) => {
  const label = kind === 'place' ? 'Place of publication' : 'Title of Publication';
  const drawerOpen = !!document.getElementById(
    kind === 'place' ? 'publication-place' : 'publication-title'
  );
  if (!drawerOpen) {
    const af = [...document.querySelectorAll('button')].find(e => /all filters/i.test(e.innerText || ''));
    if (af) af.click();
  }
  const chip = [...document.querySelectorAll('button, [role=button]')].find(
    e => (e.innerText || '').trim() === label
  );
  if (chip) chip.click();
  return label;
}"""

JS_HAS_FILTER_INPUT = """(kind) => {
  const id = kind === 'place' ? 'publication-place' : 'publication-title';
  return !!document.getElementById(id);
}"""

JS_SET_FILTER_INPUT = """(spec) => {
  const inp = document.getElementById(spec.id);
  if (!inp) return 'missing ' + spec.id;
  inp.focus();
  inp.click();
  const setVal = (v) => {
    const desc = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value');
    if (desc && desc.set) desc.set.call(inp, v);
    else inp.value = v;
    inp.dispatchEvent(new InputEvent('input', { inputType: 'insertText', data: v, bubbles: true }));
  };
  setVal('');
  for (const ch of spec.value) setVal(inp.value + ch);
  inp.dispatchEvent(new Event('change', { bubbles: true }));
  return 'set';
}"""

JS_AUTOCOMPLETE_HINTS = """(needle) => {
  const n = needle.toLowerCase();
  const nodes = [...document.querySelectorAll(
    '[role=option], [role=listbox] li, ul.MuiAutocomplete-listbox li, ' +
    '[class*="autocomplete"] li, [id*="option"]'
  )];
  const texts = nodes
    .map(e => (e.innerText || '').trim())
    .filter(t => t && t.length < 120);
  const uniq = [...new Set(texts)];
  const match = uniq.filter(t => t.toLowerCase().includes(n));
  return (match.length ? match : uniq).slice(0, 8).join(' | ');
}"""

JS_PICK_FILTER_VALUE = """(needle) => {
  const n = needle.toLowerCase();
  const candidates = [...document.querySelectorAll(
    '[role=option], [role=listbox] [role=option], ul.MuiAutocomplete-listbox li, ' +
    '[class*="Autocomplete"] li, label, li, button'
  )];
  const text = (e) => (e.innerText || '').replace(/\\s+/g, ' ').trim();
  const exact = candidates.find(e => text(e).toLowerCase() === n);
  if (exact) { exact.click(); return 'picked exact'; }
  const partial = candidates.find(e => {
    const t = text(e).toLowerCase();
    return t && (t.startsWith(n) || t.includes(n));
  });
  if (partial) { partial.click(); return 'picked partial'; }
  const listbox = document.querySelector('[role=listbox]:not([aria-hidden=true])');
  if (listbox) {
    const opt = [...listbox.querySelectorAll('[role=option], li')].find(
      e => text(e).toLowerCase().includes(n)
    );
    if (opt) { opt.click(); return 'picked listbox'; }
  }
  return 'no option';
}"""

JS_CLICK_SHOW_FILTERED = """() => {
  const btn = [...document.querySelectorAll('button')].find(e => {
    const t = (e.innerText || '').replace(/\\s+/g, ' ').trim();
    return /^Show (?:all )?[\\d,]+$/i.test(t) || /^Show [\\d,]+ results?$/i.test(t);
  });
  if (btn) {
    const label = btn.innerText.replace(/\\s+/g, ' ').trim().slice(0, 60);
    btn.click();
    return label;
  }
  return '';
}"""

JS_RESULT_COUNT = r"""() => {
  const m = document.body.innerText.match(/\d+–\d+ of [\d,]+ results/);
  return m ? m[0] : '';
}"""

JS_READ_VIEWER = """() => {
  const t = (document.body && document.body.innerText) || '';
  if (/SECURITY CHECK|review the security of your connection/i.test(t)) {
    return 'REFUSAL: Cloudflare security check.';
  }
  if (/Just a moment|you have been blocked|Access denied/i.test(t)) {
    return 'REFUSAL: ' + t.slice(0, 400);
  }
  const paywall = /start your free trial|subscribe to view|choose a (subscription|package)/i.test(t);
  if (paywall && !document.querySelector('img[src*="bl"], canvas, [class*=viewer]')) {
    return 'LOGIN: ' + t.replace(/\\s+/g, ' ').slice(0, 600);
  }
  return document.title + '\\n' + t.slice(0, 3500) + '\\nURL: ' + location.href;
}"""


def has_cf_clearance(browser: Browser) -> bool:
    return bool(browser.evaluate(fleet_challenges.JS_HAS_CLEARANCE))


def page_report(browser: Browser) -> dict:
    state = browser.evaluate(fleet_challenges.JS_PAGE_STATE) or {}
    snippet = (state.get("snippet") or "")[:400]
    return {
        "cf_clearance": has_cf_clearance(browser),
        "title": state.get("title"),
        "href": state.get("href"),
        "security_check": bool(
            re.search(r"SECURITY CHECK|review the security of your connection", snippet, re.I)
        ),
        "managed_challenge": bool(
            state.get("hasChallengePlatform") and "Just a moment" in (state.get("title") or "")
        ),
        "turnstile_widget_visible": bool(state.get("turnstileIframe") or state.get("turnstileKey")),
    }


def fail(msg: str, code: int = 1) -> None:
    print(msg, file=sys.stderr)
    sys.exit(code)


def refuse_if_guard(browser: Browser) -> None:
    msg = browser.evaluate(JS_PAGE_GUARD)
    if msg:
        fail(msg)


def dismiss_cookies(browser: Browser) -> None:
    browser.evaluate(JS_DISMISS_COOKIES)
    time.sleep(1)


def build_search_url(
    query: str,
    *,
    date_from: str = "",
    date_to: str = "",
    place: str = "",
    exact: bool = False,
    names: str = "",
    page: int = 0,
) -> str:
    """``/search-newspapers/results`` — do not pass ``publication`` here (ignored by the site)."""
    params: dict[str, str] = {}
    if query:
        params["keywords"] = query
    if names:
        params["names"] = names
    if date_from:
        params["startdate"] = date_from
    if date_to:
        params["enddate"] = date_to
    if place:
        params["place"] = place
    if exact:
        params["exactkeywordsearch"] = "true"
    if page and page > 1:
        params["page"] = str(page)
    return f"{BASE}/search-newspapers/results?" + urlencode(params, quote_via=quote_plus)


def viewer_url(article_id: str) -> str:
    raw = article_id.strip()
    if raw.startswith("http"):
        return raw
    if "image-viewer" in raw:
        return raw if raw.startswith(BASE) else f"{BASE}/{raw.lstrip('/')}"
    issue = raw.upper().replace("BL%2F", "BL/").replace("bl/", "BL/")
    if not issue.upper().startswith("BL/"):
        issue = "BL/" + issue.lstrip("/")
    return f"{BASE}/image-viewer?issue={quote(issue, safe='')}"


def _filter_chip_label(kind: str) -> str:
    return "Place of publication" if kind == "place" else "Title of Publication"


def _filter_input_id(kind: str) -> str:
    return "publication-place" if kind == "place" else "publication-title"


def snapshot_textbox_ref(browser: Browser, input_id: str) -> tuple[str, str]:
    """Match #input_id to a snapshot textbox ref (fleet DOM typing)."""
    browser.evaluate(
        f"() => {{ const el = document.getElementById({json.dumps(input_id)}); "
        "if (el) { el.focus(); el.scrollIntoView({ block: 'center' }); } }"
    )
    time.sleep(0.8)
    snap = browser.snapshot(interactive_only=True, depth=80)
    active_name = browser.evaluate(
        f"""() => {{
      const el = document.getElementById({json.dumps(input_id)});
      if (!el) return '';
      return el.getAttribute('aria-label') || el.placeholder || el.name || '';
    }}"""
    )
    needle = (active_name or input_id).strip().lower()
    best = ("", "")
    for item in snap.get("interactive_elements") or []:
        if item.get("role") != "textbox":
            continue
        name = (item.get("name") or "").strip()
        ref = item.get("ref") or ""
        if not ref:
            continue
        low = name.lower()
        if needle and needle in low:
            return ref, name or "publication filter"
        if not best[0]:
            best = (ref, name or "textbox")
    return best


def type_filter_via_fleet(browser: Browser, input_id: str, value: str) -> bool:
    ref, element = snapshot_textbox_ref(browser, input_id)
    if not ref:
        return False
    browser.type_ref(ref, element, value, clear=True)
    return True


def _click_filter_chip(browser: Browser, label: str) -> None:
    browser.evaluate(
        f"""() => {{
      const chip = [...document.querySelectorAll('button, [role=button]')].find(
        e => (e.innerText || '').replace(/\\s+/g, ' ').trim() === {json.dumps(label)}
      );
      if (chip) chip.click();
    }}"""
    )


def open_filter_panel(browser: Browser, kind: str) -> None:
    """Open the publication title/place sub-filter (``#publication-title`` / ``-place``)."""
    label = _filter_chip_label(kind)
    input_id = _filter_input_id(kind)
    for attempt in range(3):
        if browser.evaluate(f"() => ({JS_HAS_FILTER_INPUT})({json.dumps(kind)})"):
            return
        _click_filter_chip(browser, label)
        for _ in range(14):
            time.sleep(0.5)
            if browser.evaluate(f"() => ({JS_HAS_FILTER_INPUT})({json.dumps(kind)})"):
                return
        if attempt == 0:
            try:
                browser.click_dom("All filters")
            except SystemExit:
                browser.evaluate(
                    "() => [...document.querySelectorAll('button')]"
                    ".find(e => /all filters/i.test(e.innerText || ''))?.click();"
                )
            time.sleep(1)
            continue
        browser.evaluate(JS_CLOSE_FILTER_DRAWER)
        time.sleep(0.8)
        browser.evaluate(f"() => ({JS_OPEN_FILTER})({json.dumps(kind)})")
        for _ in range(14):
            time.sleep(0.5)
            if browser.evaluate(f"() => ({JS_HAS_FILTER_INPUT})({json.dumps(kind)})"):
                return
    fail(f"Could not open {label} filter (no #{input_id}).")


def _fill_filter_and_pick(browser: Browser, input_id: str, value: str) -> str:
    spec = {"id": input_id, "value": value}
    msg = browser.evaluate(f"() => ({JS_SET_FILTER_INPUT})({json.dumps(spec)})")
    if msg.startswith("missing"):
        fail(msg)
    pick = ""
    for step in range(WAIT_FILTER_SEC):
        time.sleep(1)
        pick = browser.evaluate(f"() => ({JS_PICK_FILTER_VALUE})({json.dumps(value)})")
        if pick.startswith("picked"):
            return pick
        if step == 4 and not pick.startswith("picked"):
            if type_filter_via_fleet(browser, input_id, value):
                time.sleep(2)
                browser.press_key("ArrowDown")
                time.sleep(0.4)
                browser.press_key("Enter")
                time.sleep(1)
                pick = browser.evaluate(f"() => ({JS_PICK_FILTER_VALUE})({json.dumps(value)})")
                if pick.startswith("picked"):
                    return pick
        if step >= 8 and not pick.startswith("picked"):
            ref, element = snapshot_textbox_ref(browser, input_id)
            if ref:
                browser.press_key("ArrowDown", ref=ref, element=element)
                time.sleep(0.4)
                browser.press_key("Enter", ref=ref, element=element)
                time.sleep(1)
                pick = browser.evaluate(f"() => ({JS_PICK_FILTER_VALUE})({json.dumps(value)})")
                if pick.startswith("picked"):
                    return pick
    return pick


def post_filter_search_text(text: str, newspaper: str) -> str:
    """When the drawer autocomplete never fires under CDP, keep hits that name the paper."""
    needle = newspaper.lower()
    chunks = re.split(r"\n\n+", text.strip())
    if not chunks:
        return text
    matched = [c for c in chunks[1:] if needle in c.lower()]
    banner = (
        "[Note: BNA publication autocomplete did not apply under browser-fleet/CDP; "
        f"showing {len(matched)} hit(s) on this results page whose text matches "
        f"{newspaper!r}. Use the site UI manually to apply the title filter if you need "
        "a full filtered count.]\n\n"
    )
    if not matched:
        return banner + text
    return banner + "\n\n".join([chunks[0], *matched])


def apply_publication_filter(browser: Browser, newspaper: str, before_count: str) -> bool:
    """Return True when the UI filter stuck (result count changed or autocomplete pick ok)."""
    open_filter_panel(browser, "title")
    time.sleep(1)
    pick = _fill_filter_and_pick(browser, "publication-title", newspaper)
    time.sleep(1)
    show = browser.evaluate(JS_CLICK_SHOW_FILTERED)
    if show:
        time.sleep(6)
    after = browser.evaluate(JS_RESULT_COUNT)
    if pick.startswith("picked") and (not before_count or after != before_count):
        return True
    if not pick.startswith("picked"):
        hints = browser.evaluate(f"() => ({JS_AUTOCOMPLETE_HINTS})({json.dumps(newspaper)})")
        extra = f" Suggestions seen: {hints}." if hints else ""
        print(
            f"Warning: Could not select publication {newspaper!r} in the filter autocomplete "
            f"({pick or 'no option'}).{extra} Falling back to per-page title match.",
            file=sys.stderr,
        )
        browser.evaluate(JS_CLOSE_FILTER_DRAWER)
        time.sleep(1)
        return False
    if before_count and after == before_count:
        print(
            f"Warning: Publication filter did not change result count (still {before_count}). "
            f"Autocomplete pick: {pick}. Falling back to per-page title match.",
            file=sys.stderr,
        )
        browser.evaluate(JS_CLOSE_FILTER_DRAWER)
        time.sleep(1)
        return False
    return True


def apply_place_filter(browser: Browser, place: str, before_count: str) -> None:
    open_filter_panel(browser, "place")
    time.sleep(1)
    pick = _fill_filter_and_pick(browser, "publication-place", place)
    if pick.startswith("missing"):
        fail(f"Place filter unavailable ({pick}); --place URL param may still apply.")
    time.sleep(1)
    browser.evaluate(JS_CLICK_SHOW_FILTERED)
    time.sleep(6)
    after = browser.evaluate(JS_RESULT_COUNT)
    if after == before_count and before_count:
        fail(
            f"Place filter did not change result count (still {before_count}). "
            f"Pick: {pick or 'none'}."
        )


def warmup_home(browser: Browser, *, settle_timeout_sec: float = 120) -> dict:
    browser.resize(1440, 900)
    browser.focus()
    browser.navigate(
        f"{BASE}/",
        settle=True,
        settle_timeout_sec=settle_timeout_sec,
        anticf_host=HOST,
        raise_on_settle_fail=False,
    )
    return page_report(browser)


def run_search(
    browser: Browser,
    url: str,
    *,
    newspaper: str = "",
    ui_place: str = "",
) -> str:
    report = warmup_home(browser)
    if report.get("security_check") and not report.get("cf_clearance"):
        fail(
            "Refused: BNA security check active on profile `bna` (no cf_clearance). "
            "Run `bna_search.py check` for diagnostics; see policies/automated-source-access.md § BNA."
        )
    browser.navigate(
        url,
        settle=True,
        settle_timeout_sec=90,
        anticf_host=HOST,
        raise_on_settle_fail=False,
    )
    dismiss_cookies(browser)
    refuse_if_guard(browser)
    for _ in range(12):
        time.sleep(1)
        if browser.evaluate(
            "() => /Search results/i.test(document.body.innerText) || "
            "/image-viewer/i.test(document.body.innerHTML)"
        ):
            break
    before = browser.evaluate(JS_RESULT_COUNT)
    publication_filter_applied = True
    if newspaper:
        publication_filter_applied = apply_publication_filter(browser, newspaper, before)
    if ui_place:
        before = browser.evaluate(JS_RESULT_COUNT) or before
        apply_place_filter(browser, ui_place, before)
    text = ""
    for _ in range(WAIT_RESULTS_SEC):
        time.sleep(1)
        text = browser.evaluate(JS_READ_SEARCH)
        if text.startswith("REFUSAL:") or text.startswith("LOGIN:"):
            fail(text)
        if text and (
            re.search(r"\d+–\d+ of [\d,]+ results", text)
            or "0 results" in text
            or "image-viewer" in text
        ):
            break
    if not text:
        refuse_if_guard(browser)
        fail("Empty search results (page may still be loading or blocked).")
    if newspaper and not publication_filter_applied:
        text = post_filter_search_text(text, newspaper)
    return text + "\n\n" + SUBSCRIPTION_NOTE


def run_viewer(browser: Browser, article_id: str) -> str:
    report = warmup_home(browser)
    if report.get("security_check") and not report.get("cf_clearance"):
        fail("Refused: BNA security check active on profile `bna`. Clearance is required before the viewer.")
    url = viewer_url(article_id)
    browser.navigate(
        url,
        settle=True,
        settle_timeout_sec=90,
        anticf_host=HOST,
        raise_on_settle_fail=False,
    )
    dismiss_cookies(browser)
    refuse_if_guard(browser)
    text = browser.evaluate(JS_READ_VIEWER)
    if text.startswith("REFUSAL:") or text.startswith("LOGIN:"):
        fail(text)
    if not text.strip():
        fail("Nothing read from viewer page.")
    return text + "\n\n" + SUBSCRIPTION_NOTE


def cmd_check(_args: argparse.Namespace) -> None:
    fleet_browser.PAUSE = 0
    with Browser("bna", profile="bna") as browser:
        report = warmup_home(browser, settle_timeout_sec=90)
        dismiss_cookies(browser)
        report["subscription_required_for_images"] = True
        report["findmypast_mirror"] = (
            "Many BNA titles are also on findmypast.co.uk/search-newspapers "
            "(403 from curl; same subscription gate)."
        )
        print(json.dumps(report, indent=2))


def cmd_search(args: argparse.Namespace) -> None:
    if not args.query.strip() and not args.names:
        fail("Search needs keywords and/or --names.")
    url = build_search_url(
        args.query.strip() if args.query else "",
        date_from=args.date_from or "",
        date_to=args.date_to or "",
        place=args.ui_place or "",
        exact=args.exact,
        names=args.names or "",
        page=args.page or 0,
    )
    with Browser("bna", profile="bna") as browser:
        print(
            run_search(
                browser,
                url,
                newspaper=args.newspaper or "",
                ui_place=args.ui_place or "",
            )
        )


def cmd_viewer(args: argparse.Namespace) -> None:
    with Browser("bna", profile="bna") as browser:
        print(run_viewer(browser, args.article_id))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    chk = sub.add_parser("check", help="Security check / cf_clearance diagnostic (profile bna)")
    chk.set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="Named search (one query per run)")
    sea.add_argument("query", nargs="?", default="", help="Keywords (optional if --names set)")
    sea.add_argument("--from", dest="date_from", metavar="YYYY-MM-DD")
    sea.add_argument("--to", dest="date_to", metavar="YYYY-MM-DD")
    sea.add_argument(
        "--newspaper",
        help="Title of publication filter (#publication-title in filter drawer; not a URL param)",
    )
    sea.add_argument(
        "--place",
        dest="ui_place",
        help="Place of publication filter (#publication-place); also sets place= if useful",
    )
    sea.add_argument("--names", help="Names field (two+ word names, comma-separated)")
    sea.add_argument("--exact", action="store_true", help="exactkeywordsearch=true")
    sea.add_argument("--page", type=int, default=1, help="Results page (site uses &page=N)")
    sea.set_defaults(func=cmd_search)

    view = sub.add_parser("viewer", help="Open image-viewer (subscription usually required)")
    view.add_argument("article_id", help="BL/… issue id, image-viewer URL, or full https URL")
    view.set_defaults(func=cmd_viewer)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
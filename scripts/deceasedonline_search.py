#!/usr/bin/env python3
"""Deceased Online — UK burial and cremation index (deceasedonline.com).

Name search is **free**, but **result rows require a free registered account** (search
redirects to ``login.php`` with a hit count teaser). Optional ``.env`` credentials
``DECEASEDONLINE_USERNAME`` / ``DECEASEDONLINE_PASSWORD`` log in through browser-fleet
profile ``deceasedonline`` — never commit passwords.

Terms condition 12 forbids robots and extraction tools; use named ancestor lookups
only, one search per run, **10 s** pacing. Do not bulk-download paid register images.

    .venv/bin/python scripts/deceasedonline_search.py check
    .venv/bin/python scripts/deceasedonline_search.py search Knecht --from-year 1880 --to-year 1910

Policy: policies/automated-source-access.md.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import fleet_browser
from fleet_browser import Browser

fleet_browser.PAUSE = 10.0
BASE = "https://www.deceasedonline.com"
LOGIN = f"{BASE}/login.php"

JS_LOGIN = """(creds) => {
  const u = document.querySelector('input[name="username"], #username, input[type=text]');
  const p = document.querySelector('input[name="password"], #password, input[type=password]');
  if (!u || !p) return 'no login form';
  u.value = creds.user;
  u.dispatchEvent(new Event('input', {bubbles: true}));
  p.value = creds.pass;
  p.dispatchEvent(new Event('input', {bubbles: true}));
  const btn = [...document.querySelectorAll('button, input[type=submit]')].find(
    e => /log in/i.test((e.innerText || e.value || ''))
  );
  if (btn) btn.click();
  return 'submitted';
}"""

JS_SUBMIT_HOME_SEARCH = """(spec) => {
  const s = document.getElementById('surname') || document.querySelector('[name=s]');
  if (!s) return 'no surname field';
  s.value = spec.surname;
  s.dispatchEvent(new Event('input', {bubbles: true}));
  const f = document.getElementById('f') || document.querySelector('[name=f]');
  if (f && spec.forename) {
    f.value = spec.forename;
    f.dispatchEvent(new Event('input', {bubbles: true}));
  }
  for (const [id, key] of [['b', 'from_year'], ['e', 'to_year']]) {
    const el = document.getElementById(id) || document.querySelector('[name=' + id + ']');
    if (el && spec[key]) {
      el.value = spec[key];
      el.dispatchEvent(new Event('input', {bubbles: true}));
    }
  }
  document.getElementById('searchForm_submit')?.click()
    || document.querySelector('button[type=submit]')?.click();
  return 'search';
}"""

JS_READ = r"""() => {
  const t = (document.body && document.body.innerText) || '';
  if (/Too Many|Access denied/i.test(t)) return 'REFUSAL:' + t.slice(0, 400);
  const teaser = t.match(/Your search for .* found (\d+) records?/i);
  if (teaser && /Log in or create a free account/i.test(t)) {
    return 'LOGIN_REQUIRED: ' + teaser[0] + ' — register or set DECEASEDONLINE_USERNAME in .env';
  }
  let out = '';
  const h = t.match(/Your search found[^\n]*/i) || t.match(/Search results[^\n]*/i);
  if (h) out = h[0];
  const rows = [...document.querySelectorAll('table tr, .result, .search-result')];
  if (rows.length) {
    out += '\n' + rows.slice(0, 25).map(r => r.innerText.replace(/\s+/g, ' ').trim()).filter(Boolean).join('\n');
  } else if (/login\.php/i.test(location.href)) {
    out = out || t.slice(0, 1200);
  } else {
    out = out || t.slice(0, 2500);
  }
  return out + '\nURL: ' + location.href;
}"""


def load_creds() -> tuple[str, str]:
    user = (os.environ.get("DECEASEDONLINE_USERNAME") or "").strip()
    password = (os.environ.get("DECEASEDONLINE_PASSWORD") or "").strip()
    repo_env = Path(__file__).resolve().parents[1] / ".env"
    if repo_env.is_file():
        for line in repo_env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key, val = key.strip(), val.strip().strip("'\"")
            if key == "DECEASEDONLINE_USERNAME" and not user:
                user = val
            if key == "DECEASEDONLINE_PASSWORD" and not password:
                password = val
    return user, password


def maybe_login(browser: Browser) -> None:
    user, password = load_creds()
    if not user or not password:
        return
    browser.navigate(LOGIN, settle=False)
    time.sleep(2)
    import json

    browser.evaluate(f"() => ({JS_LOGIN})({json.dumps({'user': user, 'pass': password})})")
    time.sleep(4)


def run_search(
    browser: Browser,
    surname: str,
    forename: str = "",
    from_year: str = "",
    to_year: str = "",
) -> str:
    browser.resize(1280, 900)
    maybe_login(browser)
    browser.navigate(f"{BASE}/", settle=False)
    time.sleep(2)
    import json

    spec = {
        "surname": surname,
        "forename": forename,
        "from_year": from_year,
        "to_year": to_year,
    }
    browser.evaluate(f"() => ({JS_SUBMIT_HOME_SEARCH})({json.dumps(spec)})")
    time.sleep(5)
    text = browser.evaluate(JS_READ)
    if text.startswith("REFUSAL:"):
        sys.exit(text)
    if text.startswith("LOGIN_REQUIRED:"):
        print(text, file=sys.stderr)
        sys.exit(2)
    return text


def cmd_check(_args: argparse.Namespace) -> None:
    fleet_browser.PAUSE = 0
    user, _ = load_creds()
    with Browser("deceasedonline-check", profile="deceasedonline") as browser:
        browser.navigate(f"{BASE}/", settle=False)
        time.sleep(2)
        has_form = browser.evaluate("() => !!document.getElementById('surname')")
        print(
            {
                "ok": True,
                "search_form": bool(has_form),
                "credentials_in_env": bool(user),
                "note": "Results need a free Deceased Online account unless logged in.",
            }
        )


def cmd_search(args: argparse.Namespace) -> None:
    if not args.surname.strip():
        sys.exit("Need a surname.")
    with Browser("deceasedonline", profile="deceasedonline") as browser:
        print(
            run_search(
                browser,
                args.surname.strip(),
                forename=args.forename or "",
                from_year=args.from_year or "",
                to_year=args.to_year or "",
            )
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="Home page + credential hint").set_defaults(func=cmd_check)

    sea = sub.add_parser("search", help="Burial/cremation name search (one per run)")
    sea.add_argument("surname")
    sea.add_argument("--forename", "-f", default="")
    sea.add_argument("--from-year", dest="from_year", metavar="YEAR")
    sea.add_argument("--to-year", dest="to_year", metavar="YEAR")
    sea.set_defaults(func=cmd_search)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
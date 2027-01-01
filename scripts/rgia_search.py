#!/usr/bin/env python3
"""Russian State Historical Archive, St Petersburg (RGIA) catalogue (fgurgia.ru).

    scripts/rgia_search.py search "грузинских князей" "Сагинов" [--max 4000]
    scripts/rgia_search.py page https://fgurgia.ru/object/438839

Simple search box on the home page; it finds fonds, inventories and file titles, not
the files themselves. No login. Profile ``rgia``; 10 s between requests. Stop at a
refusal or CAPTCHA (policies/automated-source-access.md).
"""
from __future__ import annotations

import argparse
import json

import fleet_browser

HOME = "https://fgurgia.ru/"
PAUSE = 10

JS_SUBMIT = """(q) => {
  const f = [...document.forms].find(f => f.querySelector('input[name="type"][value="simple"]'));
  if (!f) return false;
  const i = f.querySelector('input[name="p0.v"]');
  i.value = q; i.dispatchEvent(new Event('input', {bubbles: true}));
  (f.querySelector('button[type="submit"]') || f).click();
  return true;
}"""

JS_BODY = """() => {
  const t = document.body.innerText;
  const k = t.indexOf('О проекте');
  const links = [...document.querySelectorAll('a[href*="/object/"]')]
    .map(a => a.innerText.replace(/\\s+/g, ' ').trim() + ' <' + a.href + '>')
    .filter(s => !s.startsWith(' <') && !/^(Виртуальные выставки|Выставки|Видеоэкскурсии|ТЕМАТ|Научн|Публикации сотр|ПРОТИВО|ПОЛИТИКА|НОРМАТ|ПРИГЛАШ)/.test(s));
  return JSON.stringify({url: location.href, text: t.slice(k < 0 ? 0 : k + 9).replace(/\\n\\s*\\n+/g, '\\n').trim(), links: [...new Set(links)]});
}"""


JS_OPEN = """() => {
  const n = [...document.querySelectorAll('.jstree li.jstree-closed > i.jstree-ocl')];
  n.forEach(e => e.click());
  return n.length;
}"""


def show(browser, limit: int) -> None:
    d = json.loads(browser.evaluate(JS_BODY))
    print(d["url"])
    print(d["text"][:limit])
    print("\n".join(d["links"][:60]))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query", nargs="+")
    s.add_argument("--max", type=int, default=4000)
    p = sub.add_parser("page")
    p.add_argument("url", nargs="+")
    p.add_argument("--max", type=int, default=6000)
    a = ap.parse_args()
    with fleet_browser.Browser("fgurgia", profile="rgia") as b:
        for n, item in enumerate(a.query if a.cmd == "search" else a.url):
            if n:
                b.wait(PAUSE)
            print(f"\n##### {item}")
            b.navigate(HOME if a.cmd == "search" else item)
            b.wait(5)
            if a.cmd == "search":
                if not b.evaluate(f"() => ({JS_SUBMIT})({json.dumps(item, ensure_ascii=False)})"):
                    raise SystemExit("Search form not found on fgurgia.ru home page.")
                b.wait(9)
                if b.evaluate(JS_OPEN):  # groups such as "Дела (12)" start closed
                    b.wait(9)
            show(b, a.max)


if __name__ == "__main__":
    main()

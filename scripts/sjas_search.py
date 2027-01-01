#!/usr/bin/env python3
"""Archives of Slovenia catalogue (VAČ, vac.sjas.gov.si) through browser-fleet, 10 s apart.

  sjas_search.py search "Dalmacija" ["narodna garda" ...]   full-text catalogue search
  sjas_search.py page URL                                   text and links of one catalogue page

Catalogue text is Slovenian; French-era titles are sometimes given in French.
"""
import json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fleet_browser import Browser

FORM = "https://vac.sjas.gov.si/vac/search/getfullTextPage"
TEXT = """() => JSON.stringify({url: location.href, text: document.body.innerText.slice(0, 9000),
 links: [...document.querySelectorAll('a[href*="etails"],a[href*="uod"]')].slice(0, 60)
   .map(a => a.innerText.trim() + ' -> ' + a.href)})"""


def show(raw):
    out = json.loads(raw)
    text = out["text"].split("Dodatni iskalnik\tTektonika arhiva")[-1].split("Virtualna arhivska čitalnica (VAČ) uporablja")[0]
    print(out["url"], "\n".join(l for l in text.splitlines() if l.strip()), *out["links"], sep="\n")


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("search", "page"):
        raise SystemExit(__doc__)
    with Browser("sjas") as b:
        for arg in sys.argv[2:]:
            print(f"\n##### {arg}")
            if sys.argv[1] == "page":
                show(b.read(arg, TEXT))
                continue
            b.read(FORM, "() => !!document.getElementById('fullText')")
            b.pace()
            b.evaluate("() => { document.getElementById('fullText').value = %s;"
                       " document.getElementById('srchCmd').click(); return 1 }" % json.dumps(arg))
            time.sleep(8)
            show(b.evaluate(TEXT))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Add map coordinates and countries for places missing from web/place-geo.json.

The map only plots places listed in that file. This looks up each missing one on
OpenStreetMap (Nominatim, one request at a time) and accepts only a town or area
whose name matches. Falling back to the surrounding area is reported as
approximate; anything unmatched is left off and reported.

    scripts/geocode_places.py            # look up and write
    scripts/geocode_places.py --check    # list missing places, exit 1 if any
    scripts/geocode_places.py --no-place # list direct ancestors from 1500 on with no place at all
"""
import difflib
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEO = ROOT / "web" / "place-geo.json"
# Record wording the lookup cannot resolve -> the modern name to search for.
ALIASES = ROOT / "web" / "place-aliases.json"
MAP_START_YEAR = 1500  # same as web/lib/geo.ts
ROOT_PERSON = "I7"  # same focus as web/lib/lewisLineageFocus.ts
NON_PLACE = re.compile(r"^(before|after|about)\s", re.I)
PARENTHETICAL = re.compile(r"^(.*)\s+\([^)]+\)\s*$")


def is_mapped(place, geo):
    s = place.strip()
    while s:
        if s in geo:
            return True
        m = PARENTHETICAL.match(s)
        if not m:
            return False
        s = m[1].strip()
    return False


def direct_ancestors(tree):
    seen, stack = set(), [ROOT_PERSON]
    while stack:
        pid = stack.pop()
        if pid in seen or pid not in tree["people"]:
            continue
        seen.add(pid)
        union = tree["unions"].get(tree["people"][pid].get("birthUnionId") or "")
        stack += union["partnerIds"] if union else []
    return seen


def latest_year(*texts):
    return max((int(y) for s in texts for y in re.findall(r"\b\d{3,4}\b", s or "")), default=None)


def mapped_ancestors(tree):
    """Direct ancestors alive in 1500 or later; same rule as collectMappedAncestorIds in web/lib/geo.ts."""
    people, unions = tree["people"], tree["unions"]
    lineage, children, known = direct_ancestors(tree), {}, {}
    for pid in lineage:
        union = unions.get(people[pid].get("birthUnionId") or "")
        for parent in union["partnerIds"] if union else []:
            children.setdefault(parent, []).append(pid)

    def last_year(pid):
        if pid not in known:
            person = people[pid]
            born = latest_year(person.get("birthDate"))
            year = latest_year(person.get("deathDate")) or (born and born + 60)
            year = year or latest_year(*(r.get("period") for r in person.get("residences", [])))
            known[pid] = year or max(
                ((latest_year(people[c].get("birthDate")) or last_year(c) - 60) + 30 for c in children.get(pid, [])),
                default=9999,
            )
        return known[pid]

    return {pid for pid in lineage if last_year(pid) >= MAP_START_YEAR}


def without_place():
    """Names of direct ancestors the map cannot show (policies/places-on-the-map.md)."""
    tree = json.loads((ROOT / "family-tree.json").read_text())
    people = tree["people"]
    fields = ("birthPlace", "deathPlace", "burialPlace", "residences")
    return sorted(
        people[pid]["displayName"]
        for pid in mapped_ancestors(tree)
        if not any(people[pid].get(f) for f in fields)
    )


def ancestor_places():
    tree = json.loads((ROOT / "family-tree.json").read_text())
    seen = direct_ancestors(tree)
    places = set()
    for pid in seen:
        person = tree["people"][pid]
        places.update(person.get(k) for k in ("birthPlace", "deathPlace", "burialPlace"))
        places.update(r["place"] for r in person.get("residences", []))
    # The charts colour every birthplace, not only direct ancestors'.
    places.update(p.get("birthPlace") for p in tree["people"].values())
    return sorted(p for p in places if p and not NON_PLACE.match(p) and not p.endswith(" (assumed)"))


def plain(text):
    """Lower case, no accents or punctuation, for comparing place names."""
    text = re.sub(r"\bb(ei|\.)\s", "bei ", text)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", text.lower())


def search(query):
    """First settlement or area whose own name matches the first part of the query."""
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": query, "format": "json", "limit": 10, "accept-language": "en"}
    )
    request = urllib.request.Request(url, headers={"User-Agent": "place-geocoder/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        hits = json.load(response)
    time.sleep(1.5)
    wanted = query.split(",")[0]
    for hit in hits:
        name = hit.get("name") or hit["display_name"].split(",")[0]
        area = hit.get("class") in ("place", "boundary")
        if area and same_name(wanted, name):
            return hit
    return None


def same_name(wanted, found):
    """Equal, a hyphenated longer form ("Yverdon-les-Bains"), or one letter apart."""
    a, b = plain(wanted), plain(found)
    if a == b or plain(found.split("-")[0]) == a:
        return True
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.93


def candidates(place):
    """Queries to try, most exact first, as (query, is_exact)."""
    name = re.sub(r"\s*\([^)]*\)", "", place).split(" / ")[0].strip()
    parts = [p.strip() for p in name.split(",")]
    yield ", ".join(parts), True
    if len(parts) > 2:  # skip historic county names: "Swansea, Wales"
        yield f"{parts[0]}, {parts[-1]}", True
    # Drop leading parts, but never fall back to a country on its own.
    for start in range(1, len(parts) - 1):
        yield ", ".join(parts[start:]), False
        if len(parts) - start > 2:
            yield f"{parts[start]}, {parts[-1]}", False


def add_countries(geo):
    """Store each place's country (and, in Britain, nation) for the chart colours."""
    todo = [k for k, v in geo.items() if "cc" not in v]
    for place in todo:
        url = "https://nominatim.openstreetmap.org/reverse?" + urllib.parse.urlencode(
            {"lat": geo[place]["lat"], "lon": geo[place]["lng"], "format": "json", "zoom": 8, "accept-language": "en"}
        )
        request = urllib.request.Request(url, headers={"User-Agent": "place-geocoder/1.0"})
        with urllib.request.urlopen(request, timeout=30) as response:
            address = json.load(response).get("address", {})
        time.sleep(1.5)
        if "country_code" not in address:
            print(f"NO COUNTRY  {place}", flush=True)
            continue
        geo[place] = {**geo[place], "cc": address["country_code"]}
        if address["country_code"] == "gb":
            geo[place]["nation"] = address.get("state", "")
        GEO.write_text(json.dumps(geo, indent=2, ensure_ascii=False) + "\n")


def main():
    if "--no-place" in sys.argv:
        names = without_place()
        print(f"{len(names)} direct ancestors from {MAP_START_YEAR} on have no place on the map: " + "; ".join(names))
        return 0
    geo = json.loads(GEO.read_text())
    missing = [p for p in ancestor_places() if not is_mapped(p, geo)]
    if "--check" in sys.argv:
        print("\n".join(missing) or "All ancestor places are on the map.")
        return 1 if missing else 0

    aliases = json.loads(ALIASES.read_text())
    for place in missing:
        hit, exact = None, False
        if place in aliases:
            hit = search(aliases[place])
        elif " " not in place and "," not in place:
            pass  # a bare word matches places worldwide; see the reuse pass below
        else:
            for query, exact in candidates(place):
                hit = search(query)
                if hit:
                    break
        if hit:
            geo[place] = {"lat": round(float(hit["lat"]), 7), "lng": round(float(hit["lon"]), 7)}
            note = "ok         " if exact else "APPROXIMATE"
            print(f"{note} {place}  ->  {hit['display_name']}", flush=True)
        GEO.write_text(json.dumps(geo, indent=2, ensure_ascii=False) + "\n")
    # A shorter spelling of a place we hold ("Llywel" for "Llywel, Powys") is the same place.
    for place in missing:
        if place in geo:
            continue
        fuller = sorted(k for k in geo if k.startswith(f"{place}, "))
        if fuller:
            geo[place] = geo[fuller[0]]
            print(f"ok          {place}  ->  same as {fuller[0]}")
        else:
            print(f"NOT FOUND   {place}")
    GEO.write_text(json.dumps(geo, indent=2, ensure_ascii=False) + "\n")
    add_countries(geo)
    return 0


if __name__ == "__main__":
    sys.exit(main())

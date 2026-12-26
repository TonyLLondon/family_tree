#!/usr/bin/env python3
"""
Rebuild ancestor-tracker.md slot tables from the JSON Ahnentafel walk.

Root: Archer I7 (Sloan I6 shares the same parents). Dead-end commentary and the
branch guide are preserved from the existing tracker.

  .venv/bin/python scripts/generate_ancestor_tracker.py
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
JSON_PATH = REPO / "family-tree.json"
TRACKER = REPO / "ancestor-tracker.md"
ROOT = "I7"

GEN_LABELS = {
    0: "Self",
    1: "Parents",
    2: "Grandparents",
    3: "Great-grandparents",
    4: "2×great-grandparents",
    5: "3×great-grandparents",
    6: "4×great-grandparents",
}


def year_token(raw: object) -> str:
    if raw is None:
        return "?"
    s = str(raw).strip()
    if not s:
        return "?"
    m = re.search(r"(\d{4})", s)
    if not m:
        return "?"
    year = m.group(1)
    if re.match(r"^(c\.|~|abt|about)\b", s, re.I) or s.startswith("~"):
        return f"~{year}"
    return year


def dates_of(rec: dict) -> str:
    b = year_token(rec.get("birthDate") or rec.get("birthDateAlt"))
    d = year_token(rec.get("deathDate"))
    if b == "?" and d == "?":
        return "?–?"
    if d == "?":
        return f"{b}–" if rec.get("birthDate") and not rec.get("deathDate") else f"{b}–?"
    return f"{b}–{d}"


def split_name(display: str) -> tuple[str, str]:
    cleaned = re.sub(r"\s*\([^)]*\)\s*", " ", display).strip()
    parts = cleaned.split()
    if not parts:
        return display, "—"
    surname_bits = [
        p
        for p in parts
        if p.replace("-", "").replace("'", "").isupper() and any(ch.isalpha() for ch in p)
    ]
    if surname_bits:
        given = " ".join(p for p in parts if p not in surname_bits) or parts[0]
        return given, " ".join(surname_bits)
    if len(parts) == 1:
        return parts[0], "—"
    return " ".join(parts[:-1]), parts[-1]


def parents_ordered(pid: str, people: dict, unions: dict) -> tuple[str | None, str | None]:
    rec = people.get(pid) or {}
    bu = rec.get("birthUnionId")
    if not bu or bu not in unions:
        return None, None
    partner_ids = [p for p in (unions[bu].get("partnerIds") or []) if p in people]
    father = mother = None
    leftover: list[str] = []
    for par in partner_ids:
        sex = (people[par].get("sex") or "").upper()
        if sex == "M" and father is None:
            father = par
        elif sex == "F" and mother is None:
            mother = par
        else:
            leftover.append(par)
    for par in leftover:
        if father is None:
            father = par
        elif mother is None:
            mother = par
    return father, mother


def ahnentafel(people: dict, unions: dict) -> dict[int, str]:
    slots: dict[int, str] = {}
    if ROOT not in people:
        return slots
    slots[1] = ROOT
    queue = [1]
    while queue:
        n = queue.pop(0)
        pid = slots.get(n)
        if not pid:
            continue
        father, mother = parents_ordered(pid, people, unions)
        if father:
            slots[2 * n] = father
            queue.append(2 * n)
        if mother:
            slots[2 * n + 1] = mother
            queue.append(2 * n + 1)
    return slots


def location_of(rec: dict) -> str:
    place = rec.get("birthPlace") or rec.get("deathPlace") or "?"
    return str(place).replace("|", "\\|")


def page_cell(rec: dict) -> str:
    pp = rec.get("personPage")
    if isinstance(pp, str) and pp.strip():
        return f"[page]({pp})"
    return "—"


def name_cells(rec: dict) -> tuple[str, str]:
    given, surname = split_name(rec.get("displayName") or rec.get("id") or "?")
    mark = " 🔗⚠" if rec.get("birthLinkStatus") == "unconfirmed" else ""
    given = given.replace("|", "\\|") + mark
    surname = surname.replace("|", "\\|")
    return given, surname


def extract_section(text: str, start: str, end: str | None) -> str:
    i = text.find(start)
    if i < 0:
        return ""
    if end:
        j = text.find(end, i + len(start))
        if j < 0:
            return text[i:].rstrip() + "\n"
        return text[i:j].rstrip() + "\n"
    return text[i:].rstrip() + "\n"


def coverage_table(slots: dict[int, str], people: dict) -> tuple[str, int, int]:
    max_slot = max(slots) if slots else 1
    max_gen = int(math.floor(math.log2(max_slot)))
    lines = [
        "## Coverage summary\n\n",
        "| Gen | Relation | Slots | Known | % | With dates | With page |\n",
        "|-----|----------|-------|-------|---|------------|----------|\n",
    ]
    total = 0
    for g in range(0, max_gen + 1):
        start = 1 if g == 0 else 2**g
        end = 1 if g == 0 else 2 ** (g + 1) - 1
        nslots = end - start + 1
        known_ids = [slots[s] for s in range(start, end + 1) if s in slots]
        known = len(known_ids)
        total += known
        with_dates = sum(
            1
            for pid in known_ids
            if people[pid].get("birthDate") or people[pid].get("deathDate")
        )
        with_page = sum(1 for pid in known_ids if people[pid].get("personPage"))
        pct = int(round(100 * known / nslots)) if nslots else 0
        rel = GEN_LABELS.get(g, f"{g}×great" if g < 4 else f"{g - 2}×great")
        if g >= 4:
            rel = f"{g - 2}×great"
        if g == 3:
            rel = "Great-grandparents"
        lines.append(
            f"| {g} | {rel} | {nslots} | {known} | {pct}% | {with_dates} | {with_page} |\n"
        )
    unique = len(set(slots.values()))
    lines.append(
        f"\n**Total: {total} ancestor slots across {max_gen + 1} generations.** "
        f"({unique} unique individuals.)\n"
    )
    return "".join(lines), total, unique


def generation_tables(slots: dict[int, str], people: dict) -> str:
    max_slot = max(slots) if slots else 1
    max_gen = int(math.floor(math.log2(max_slot)))
    out: list[str] = []
    for g in range(0, min(max_gen, 6) + 1):
        start = 1 if g == 0 else 2**g
        end = 1 if g == 0 else 2 ** (g + 1) - 1
        known = [s for s in range(start, end + 1) if s in slots]
        label = GEN_LABELS.get(g, f"Generation {g}")
        out.append(f"## Generation {g} — {label}\n\n")
        if g <= 2:
            out.append("| # | Name | Surname | Dates | Location | ID | Page |\n")
            out.append("|---|------|---------|-------|----------|-----|------|\n")
        else:
            out.append("| # | Name | Surname | Dates | Location | Branch | ID | Page |\n")
            out.append("|---|------|---------|-------|----------|--------|-----|------|\n")
        for s in known:
            rec = people[slots[s]]
            given, surname = name_cells(rec)
            row = (
                f"| {s} | {given} | **{surname}** | {dates_of(rec)} | {location_of(rec)} | "
            )
            if g <= 2:
                row += f"{slots[s]} | {page_cell(rec)} |\n"
            else:
                row += f"— | {slots[s]} | {page_cell(rec)} |\n"
            out.append(row)
        out.append("\n")

    if max_gen >= 7:
        out.append("## Generations 7– — deep ancestry (known slots only)\n\n")
        out.append("From here only known ancestors are listed. Empty slots omitted.\n\n")
        for g in range(7, max_gen + 1):
            start = 2**g
            end = 2 ** (g + 1) - 1
            known = [s for s in range(start, end + 1) if s in slots]
            out.append(f"### Generation {g} ({len(known)} of {end - start + 1} known)\n\n")
            out.append("| # | Name | Surname | Dates | Location | ID | Page |\n")
            out.append("|---|------|---------|-------|----------|-----|------|\n")
            for s in known:
                rec = people[slots[s]]
                given, surname = name_cells(rec)
                out.append(
                    f"| {s} | {given} | **{surname}** | {dates_of(rec)} | "
                    f"{location_of(rec)} | {slots[s]} | {page_cell(rec)} |\n"
                )
            out.append("\n")
    return "".join(out)


def surname_index(slots: dict[int, str], people: dict) -> str:
    by_surname: dict[str, list[int]] = {}
    for slot, pid in slots.items():
        _, surname = split_name(people[pid].get("displayName") or pid)
        key = surname if surname != "—" else "(no surname)"
        by_surname.setdefault(key, []).append(slot)
    lines = ["## Surname index\n\n", "| Surname | Deepest gen | Slots | Earliest slot |\n",
             "|---------|-------------|-------|---------------|\n"]
    rows = []
    for surname, slot_list in by_surname.items():
        deepest = max(int(math.floor(math.log2(s))) for s in slot_list)
        rows.append((surname.lower(), surname, deepest, len(slot_list), min(slot_list)))
    for _, surname, deepest, n, earliest in sorted(rows):
        lines.append(f"| **{surname}** | Gen {deepest} | {n} | {earliest} |\n")
    lines.append("\n")
    return "".join(lines)


def main() -> int:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    people, unions = data["people"], data["unions"]
    slots = ahnentafel(people, unions)
    existing = TRACKER.read_text(encoding="utf-8") if TRACKER.is_file() else ""
    branch = extract_section(existing, "## Branch guide", "## Coverage summary")
    dead = extract_section(existing, "## Dead ends", None)
    if not dead:
        dead = (
            "## Dead ends — research priorities\n\n"
            "Hand-kept research commentary. Slot tables above are generated from JSON.\n"
        )

    cov, total, unique = coverage_table(slots, people)
    header = (
        "# Ancestor tracker — Archer & Sloan Lewis\n\n"
        "Ahnentafel chart tracking every direct ancestor. Father of person *n* = slot 2*n*, "
        "mother = slot 2*n*+1. Archer and Sloan share parents, so this chart is identical for both.\n\n"
        "Slot, name, dates, id, and page are generated from `family-tree.json` "
        "(`scripts/generate_ancestor_tracker.py`). Dead-end commentary below is hand-kept.\n\n"
        "**Status key:** ✓ confirmed by primary record · ⚠ name only (from another person's record) · "
        "🔗⚠ person confirmed but link to *their* parent unconfirmed · — unknown slot\n\n"
    )
    body = [header]
    if branch:
        body.append(branch)
        body.append("\n")
    else:
        body.append("## Branch guide\n\nSee surname index and dead ends.\n\n")
    body.append(cov)
    body.append("\n---\n\n")
    body.append(generation_tables(slots, people))
    body.append("---\n\n")
    body.append(surname_index(slots, people))
    body.append("---\n\n")
    body.append(dead if dead.endswith("\n") else dead + "\n")
    TRACKER.write_text("".join(body), encoding="utf-8")
    print(f"Wrote {TRACKER.name}: {total} slots, {unique} unique, root {ROOT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

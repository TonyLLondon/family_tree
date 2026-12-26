#!/usr/bin/env python3
"""
Validate published identity, YAML/JSON agreement, tracker, and coverage list.

  .venv/bin/python scripts/validate_vault_identity.py
"""

from __future__ import annotations

import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
JSON_PATH = REPO / "family-tree.json"
PEOPLE_DIR = REPO / "people"
TRACKER = REPO / "ancestor-tracker.md"
COVERAGE = PEOPLE_DIR / "ancestor-coverage-list.md"
SKIP_MD = frozenset({"ancestor-coverage-list.md", "person-pages-extension-plan.md"})
TREE_ID_RE = re.compile(r"^I\d+$")
ROOTS = ("I7", "I6")
TRACKER_ROOT = "I7"


def load_frontmatter(path: Path) -> dict | None:
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return None
    end = text.find("\n---\n", 3)
    if end == -1:
        return None
    try:
        fm = yaml.safe_load(text[3:end])
    except yaml.YAMLError:
        return None
    return fm if isinstance(fm, dict) else None


def normalize_slug(item: object) -> str | None:
    if item is None or isinstance(item, bool):
        return None
    s = str(item).strip().replace("\\", "/")
    if not s:
        return None
    if s.startswith("people/"):
        s = s[7:]
    if s.lower().endswith(".md"):
        s = s[:-3]
    s = s.strip()
    if not s or " " in s:
        return None
    return s


def slug_list(fm: dict, keys: tuple[str, ...]) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for key in keys:
        raw = fm.get(key)
        if raw is None:
            continue
        values = raw if isinstance(raw, list) else [raw]
        for item in values:
            sl = normalize_slug(item)
            if sl:
                out.append((key, sl))
    return out


def clean_vital(val) -> str | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, int):
        return str(val)
    s = str(val).strip()
    if not s or s.lower() == "unknown":
        return None
    if " (" in s:
        s = s.split(" (", 1)[0].strip()
    return s or None


def parents_of(pid: str, people: dict, unions: dict) -> list[str]:
    rec = people.get(pid) or {}
    bu = rec.get("birthUnionId")
    if not bu or bu not in unions:
        return []
    return [p for p in (unions[bu].get("partnerIds") or []) if p in people]


def children_of(pid: str, people: dict, unions: dict) -> list[str]:
    rec = people.get(pid) or {}
    out: list[str] = []
    for uid in rec.get("spouseUnionIds") or []:
        u = unions.get(uid) or {}
        for cid in u.get("childIds") or []:
            if cid in people and cid not in out:
                out.append(cid)
    return out


def blood_ids(people: dict, unions: dict) -> set[str]:
    out: set[str] = set()
    stack = [r for r in ROOTS if r in people]
    while stack:
        pid = stack.pop()
        if pid in out:
            continue
        out.add(pid)
        stack.extend(parents_of(pid, people, unions))
    return out


def parents_ordered(pid: str, people: dict, unions: dict) -> tuple[str | None, str | None]:
    partner_ids = parents_of(pid, people, unions)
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
    if TRACKER_ROOT not in people:
        return slots
    slots[1] = TRACKER_ROOT
    queue = [1]
    while queue:
        n = queue.pop(0)
        pid = slots[n]
        father, mother = parents_ordered(pid, people, unions)
        if father:
            slots[2 * n] = father
            queue.append(2 * n)
        if mother:
            slots[2 * n + 1] = mother
            queue.append(2 * n + 1)
    return slots


def parse_tracker_slots(text: str) -> dict[int, tuple[str, str]]:
    """Return slot -> (id, row text). Range rows like 56–63 are ignored."""
    found: dict[int, tuple[str, str]] = {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells or not re.fullmatch(r"\d+", cells[0]):
            continue
        slot = int(cells[0])
        ids = [c for c in cells if TREE_ID_RE.fullmatch(c)]
        if not ids:
            continue
        found[slot] = (ids[0], line)
    return found


def parse_coverage_ids(text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for line in text.splitlines():
        m = re.match(r"\| `(I\d+)` \| .* \| `([^`]+)` \|", line)
        if m:
            found[m.group(1)] = m.group(2)
            continue
        m = re.match(r"\| `(I\d+)` \|", line)
        if m:
            found[m.group(1)] = ""
    return found


def main() -> int:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    people, unions = data["people"], data["unions"]
    errs: list[str] = []

    pages: dict[str, tuple[Path, dict, str | None]] = {}
    tid_to_pages: dict[str, list[str]] = defaultdict(list)
    for path in sorted(PEOPLE_DIR.glob("*.md")):
        if path.name in SKIP_MD:
            continue
        fm = load_frontmatter(path)
        if fm is None:
            continue
        raw = fm.get("treeId")
        tid = None
        if raw is not None:
            tid = str(raw).strip().strip('"').strip("'")
        pages[path.stem] = (path, fm, tid)
        if not tid:
            continue
        if not TREE_ID_RE.match(tid):
            errs.append(f"{path.name}: treeId {tid!r} is not a JSON id")
            continue
        if tid not in people:
            errs.append(f"{path.name}: treeId {tid} is absent from JSON")
        tid_to_pages[tid].append(path.name)

    for tid, names in sorted(tid_to_pages.items()):
        if len(names) > 1:
            errs.append(f"treeId {tid} claimed by {', '.join(names)}")

    page_owners: dict[str, list[str]] = defaultdict(list)
    for pid, rec in people.items():
        pp = rec.get("personPage")
        if not pp:
            continue
        page_owners[pp].append(pid)
        path = REPO / pp
        if not path.is_file():
            errs.append(f"{pid} personPage missing: {pp}")
            continue
        stem = Path(pp).stem
        page_tid = pages.get(stem, (None, None, None))[2]
        if page_tid != pid:
            errs.append(f"{pid} personPage {pp} has treeId {page_tid!r}")
    for pp, ids in page_owners.items():
        if len(ids) > 1:
            errs.append(f"personPage {pp} shared by {', '.join(ids)}")

    vital_pairs = (
        ("born", "birthDate"),
        ("died", "deathDate"),
        ("birth_place", "birthPlace"),
        ("death_place", "deathPlace"),
    )

    for stem, (path, fm, tid) in pages.items():
        if not tid or not TREE_ID_RE.match(tid) or tid not in people:
            continue
        rec = people[tid]
        json_parents = set(parents_of(tid, people, unions))
        json_children = set(children_of(tid, people, unions))

        for key, sl in slug_list(fm, ("father", "mother", "parents")):
            target = pages.get(sl)
            if not target:
                errs.append(f"{path.name}: {key} {sl!r} has no person page")
                continue
            ttid = target[2]
            if not ttid or not TREE_ID_RE.match(str(ttid)):
                errs.append(f"{path.name}: {key} {sl!r} does not resolve to a JSON id")
                continue
            if ttid not in json_parents:
                errs.append(
                    f"{path.name}: {key} {sl!r} ({ttid}) is not a JSON parent of {tid}"
                )

        for key, sl in slug_list(fm, ("children",)):
            target = pages.get(sl)
            if not target:
                errs.append(f"{path.name}: child {sl!r} has no person page")
                continue
            ttid = target[2]
            if not ttid or not TREE_ID_RE.match(str(ttid)):
                errs.append(f"{path.name}: child {sl!r} does not resolve to a JSON id")
                continue
            if ttid not in json_children:
                errs.append(
                    f"{path.name}: child {sl!r} ({ttid}) is not a JSON child of {tid}"
                )

        for yk, jk in vital_pairs:
            yv = clean_vital(fm.get(yk))
            jv = clean_vital(rec.get(jk))
            if yv and jv and yv != jv:
                if yv[:4] == jv[:4] and (len(yv) == 4 or len(jv) == 4):
                    continue
                errs.append(f"{path.name}: YAML {yk}={yv!r} disagrees with JSON {jk}={jv!r}")

        if rec.get("birthLinkStatus") == "unconfirmed":
            status = str(fm.get("research_status") or "")
            # Page banner is optional; JSON mark is the published flag.
            _ = status

    slots = ahnentafel(people, unions)
    if TRACKER.is_file():
        tracker_text = TRACKER.read_text(encoding="utf-8")
        tracker_slots = parse_tracker_slots(tracker_text)
        for slot, pid in slots.items():
            got = tracker_slots.get(slot)
            if not got:
                errs.append(f"tracker missing slot {slot} ({pid})")
                continue
            if got[0] != pid:
                errs.append(f"tracker slot {slot} is {got[0]}, JSON walk is {pid}")
            rec = people[pid]
            if rec.get("birthLinkStatus") == "unconfirmed" and "🔗⚠" not in got[1]:
                errs.append(f"tracker slot {slot} ({pid}) omits unconfirmed mark")
            pp = rec.get("personPage")
            if pp and pp not in got[1]:
                errs.append(f"tracker slot {slot} ({pid}) page does not match {pp}")
        for slot, (pid, _) in tracker_slots.items():
            if slot not in slots:
                errs.append(f"tracker slot {slot} ({pid}) is not on the JSON walk")
            elif pid not in people:
                errs.append(f"tracker slot {slot} id {pid} missing from JSON")
    else:
        errs.append("ancestor-tracker.md missing")

    blood = blood_ids(people, unions)
    if COVERAGE.is_file():
        cov = parse_coverage_ids(COVERAGE.read_text(encoding="utf-8"))
        if set(cov) != blood:
            missing = sorted(blood - set(cov))
            extra = sorted(set(cov) - blood)
            if missing:
                errs.append(f"coverage list missing JSON ids: {', '.join(missing[:20])}")
            if extra:
                errs.append(f"coverage list extra ids: {', '.join(extra[:20])}")
        for pid, listed in cov.items():
            pp = people.get(pid, {}).get("personPage") or ""
            if listed and pp and listed != pp:
                errs.append(f"coverage list {pid} page {listed} != JSON {pp}")
            if listed and not pp:
                errs.append(f"coverage list {pid} lists {listed} but JSON has no personPage")
    else:
        errs.append("people/ancestor-coverage-list.md missing")

    if errs:
        print(f"FAIL validate_vault_identity.py: {len(errs)} issue(s)", file=sys.stderr)
        for e in errs:
            print(f"  {e}", file=sys.stderr)
        return 1
    print(
        f"OK vault identity: {len(tid_to_pages)} published pages, "
        f"{len(slots)} tracker slots, {len(blood)} coverage ids"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

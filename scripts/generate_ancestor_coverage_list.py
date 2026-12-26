#!/usr/bin/env python3
"""
Build people/ancestor-coverage-list.md from the JSON blood-line walk.

Roots: Archer I7 and Sloan I6.

  .venv/bin/python scripts/generate_ancestor_coverage_list.py
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
JSON_PATH = REPO / "family-tree.json"
OUT = REPO / "people" / "ancestor-coverage-list.md"
ROOTS = ("I7", "I6")


def parents_of(pid: str, people: dict, unions: dict) -> list[str]:
    rec = people.get(pid) or {}
    bu = rec.get("birthUnionId")
    if not bu or bu not in unions:
        return []
    return [p for p in (unions[bu].get("partnerIds") or []) if p in people]


def blood_walk(people: dict, unions: dict) -> dict[str, int]:
    gen: dict[str, int] = {}
    stack = [(r, 0) for r in ROOTS if r in people]
    while stack:
        pid, g = stack.pop()
        if pid in gen and gen[pid] <= g:
            continue
        gen[pid] = g
        for par in parents_of(pid, people, unions):
            stack.append((par, g + 1))
    return gen


def page_status(repo: Path, rec: dict) -> tuple[str, str]:
    pp = rec.get("personPage")
    if isinstance(pp, str) and pp.strip():
        exists = (repo / pp).is_file()
        return pp, "yes" if exists else "**no**"
    return "—", "**no**"


def main() -> int:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    people, unions = data["people"], data["unions"]
    gen = blood_walk(people, unions)
    by_gen: dict[int, list[str]] = {}
    for pid, g in gen.items():
        by_gen.setdefault(g, []).append(pid)

    o: list[str] = []
    o.append("# Ancestor coverage list (strict parent chain)\n\n")
    o.append(
        "**Anchor:** Archer Lewis (`I7`) and Sloan Lewis (`I6`). "
        "Walk is `family-tree.json` `birthUnionId` → parents.\n\n"
    )
    o.append(
        "**Rule:** Only people who appear as **father or mother** walking up from the anchors. "
        "No siblings, and no spouses except as they are themselves ancestors.\n\n"
    )
    o.append(
        "**Not on this list (collateral Persia line):** "
        "[Tamar Saginian](tamar-saginian.md) and [Dr. William Cormick](william-cormick.md) "
        "— Anna’s sister line; keep separate narrative pages.\n\n"
    )
    o.append(f"**Total distinct people on this walk:** {len(gen)}\n\n")
    o.append(
        "**JSON id**, **personPage**, and **Has page?** come from `family-tree.json`. "
        "Unconfirmed parent links are marked in the Name column.\n\n"
        "---\n"
    )

    maxg = max(by_gen) if by_gen else 0
    for g in range(0, maxg + 1):
        o.append(f"\n## Generation {g}\n\n")
        o.append("| JSON | Name | Target `people/` file | Has page? |\n")
        o.append("|------|------|----------------------|----------|\n")
        for pid in sorted(by_gen[g], key=lambda x: (people[x].get("displayName") or "", x)):
            rec = people[pid]
            name = (rec.get("displayName") or pid).replace("|", "\\|")
            if rec.get("birthLinkStatus") == "unconfirmed":
                name = f"{name} 🔗⚠"
            path, has = page_status(REPO, rec)
            target = f"`{path}`" if path != "—" else "—"
            o.append(f"| `{pid}` | {name} | {target} | {has} |\n")

    n_have = 0
    for pid in gen:
        path, has = page_status(REPO, people[pid])
        if has == "yes":
            n_have += 1
    o.append("\n---\n\n## Coverage snapshot\n\n")
    o.append(f"- Person files that exist today: **{n_have}** / **{len(gen)}**\n")
    o.append(f"- Missing articles: **{len(gen) - n_have}**\n")
    o.append("\n---\n\n## Regenerate\n\n")
    o.append("```bash\n.venv/bin/python scripts/generate_ancestor_coverage_list.py\n```\n")

    OUT.write_text("".join(o), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(REPO)} ({len(gen)} individuals, gen 0..{maxg})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

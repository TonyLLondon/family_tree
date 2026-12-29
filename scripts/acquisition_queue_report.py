#!/usr/bin/env python3
"""
Print views of sources/acquisition/queue.yaml.

This is a read-only report (counts, P1, group by access.repository).
It does not verify corpus_slug, PDFs, or media globs — see
policies/acquisition-queue.md.

Run from repo root:
  .venv/bin/python scripts/acquisition_queue_report.py
  .venv/bin/python scripts/acquisition_queue_report.py --priority P1
  .venv/bin/python scripts/acquisition_queue_report.py --repository tna
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
QUEUE = REPO / "sources" / "acquisition" / "queue.yaml"


def load_items() -> list[dict]:
    data = yaml.safe_load(QUEUE.read_text(encoding="utf-8"))
    items = data.get("items") if isinstance(data, dict) else None
    if not isinstance(items, list):
        raise SystemExit(f"{QUEUE}: expected mapping with items: list")
    return items


def access_repo(item: dict) -> str:
    access = item.get("access") or {}
    if not isinstance(access, dict):
        return "(none)"
    repo = access.get("repository")
    return str(repo) if repo else "(none)"


def access_site(item: dict) -> str:
    access = item.get("access") or {}
    if not isinstance(access, dict):
        return ""
    site = access.get("site")
    return str(site) if site else ""


def matches(item: dict, *, status: str | None, priority: str | None, repository: str | None) -> bool:
    if status and item.get("status") != status:
        return False
    if priority and item.get("priority") != priority:
        return False
    if repository:
        repo = access_repo(item)
        if repository == "(none)":
            if repo != "(none)":
                return False
        elif repo != repository:
            return False
    return True


def print_row(item: dict) -> None:
    pri = item.get("priority") or "—"
    status = item.get("status") or "?"
    repo = access_repo(item)
    site = access_site(item)
    loc = repo if not site else f"{repo}/{site}"
    title = item.get("title") or ""
    print(f"  {item.get('id', '?'):<52} {status:<8} {pri:<4} {loc:<28} {title}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Print acquisition queue views")
    parser.add_argument("--status", help="Filter by status (open, partial, blocked, …)")
    parser.add_argument("--priority", help="Filter by priority (P0–P3)")
    parser.add_argument(
        "--repository",
        help="Filter by access.repository (tna, bl, …) or '(none)'",
    )
    args = parser.parse_args()

    items = load_items()
    filtered = [
        i
        for i in items
        if matches(i, status=args.status, priority=args.priority, repository=args.repository)
    ]

    print(f"Queue: {QUEUE.relative_to(REPO)}")
    print(f"Rows: {len(items)} total · {len(filtered)} shown")
    print()

    print("By status")
    for key, n in sorted(Counter(i.get("status") or "?" for i in items).items()):
        print(f"  {key:<10} {n}")
    print()

    print("By priority")
    pri_counts = Counter(i.get("priority") or "(none)" for i in items)
    for key in ["P0", "P1", "P2", "P3", "(none)"]:
        if key in pri_counts:
            print(f"  {key:<10} {pri_counts[key]}")
    print()

    print("By access.repository")
    repo_counts = Counter(access_repo(i) for i in items)
    for key, n in sorted(repo_counts.items(), key=lambda kv: (kv[0] == "(none)", kv[0])):
        print(f"  {key:<10} {n}")
    print()

    show_p1 = args.priority is None and args.status is None and args.repository is None
    if show_p1:
        p1 = [i for i in items if i.get("priority") == "P1"]
        print(f"P1 ({len(p1)})")
        for item in p1:
            print_row(item)
        print()

        print("Grouped by access.repository")
        groups: dict[str, list[dict]] = defaultdict(list)
        for item in items:
            groups[access_repo(item)].append(item)
        for repo in sorted(groups, key=lambda r: (r == "(none)", r)):
            rows = groups[repo]
            print(f"  [{repo}] {len(rows)}")
            if repo != "(none)":
                for item in rows:
                    print_row(item)
        print()
        print("Rows without access.repository are listed only as a count.")
        print("Add access.repository / access.site on the queue row when the hold is physical.")
    else:
        label_parts = []
        if args.status:
            label_parts.append(f"status={args.status}")
        if args.priority:
            label_parts.append(f"priority={args.priority}")
        if args.repository:
            label_parts.append(f"repository={args.repository}")
        print("Filtered: " + ", ".join(label_parts))
        for item in filtered:
            print_row(item)

    return 0


if __name__ == "__main__":
    sys.exit(main())

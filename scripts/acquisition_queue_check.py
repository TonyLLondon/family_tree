#!/usr/bin/env python3
"""
Verify sources/acquisition/queue.yaml rows against corpus bundles (and optional media globs).

Hand-maintain queue.yaml; this script only checks corpus_slug / requires_pdf / media_globs.

  .venv/bin/python scripts/acquisition_queue_check.py
  .venv/bin/python scripts/acquisition_queue_check.py --apply
  .venv/bin/python scripts/acquisition_queue_check.py --actionable
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

REPO = Path(__file__).resolve().parents[1]
QUEUE_PATH = REPO / "sources" / "acquisition" / "queue.yaml"
CORPUS = REPO / "sources" / "corpus"


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_queue() -> dict[str, Any]:
    if not QUEUE_PATH.is_file():
        return {"version": 1, "items": []}
    data = yaml.safe_load(QUEUE_PATH.read_text(encoding="utf-8")) or {}
    data.setdefault("version", 1)
    data.setdefault("items", [])
    return data


def corpus_slugs() -> set[str]:
    if not CORPUS.is_dir():
        return set()
    return {
        p.name
        for p in CORPUS.iterdir()
        if p.is_dir() and (p / "source.yaml").is_file()
    }


def bundle_has_canonical_pdf(slug: str) -> bool:
    root = CORPUS / slug
    sy_path = root / "source.yaml"
    if not sy_path.is_file():
        return False
    sy = yaml.safe_load(sy_path.read_text(encoding="utf-8")) or {}
    files = sy.get("files") or {}
    if isinstance(files, dict) and files.get("media_reference"):
        ref = files["media_reference"]
        if isinstance(ref, str) and ref.lower().endswith(".pdf"):
            return (REPO / ref).is_file()
    return (root / "original.pdf").is_file()


def bundle_has_substance(slug: str) -> tuple[bool, list[str]]:
    notes: list[str] = []
    root = CORPUS / slug
    if not (root / "source.yaml").is_file():
        return False, ["no source.yaml"]
    if (root / "reference.md").is_file():
        notes.append("reference.md")
    for name in ("extracted.pdf.md", "extracted.web.md", "transcription.md"):
        if (root / name).is_file():
            notes.append(name)
            break
    sy = yaml.safe_load((root / "source.yaml").read_text(encoding="utf-8")) or {}
    files = sy.get("files") or {}
    if isinstance(files, dict) and files.get("media_reference"):
        notes.append("media_reference")
    return (bool(notes), notes or ["thin bundle"])


def glob_exists(pattern: str) -> bool:
    pat = pattern.replace("\\", "/").strip()
    if pat.startswith("/") or ".." in pat.split("/"):
        return False
    return any(REPO.glob(pat))


def compute_item(item: dict[str, Any], slugs: set[str]) -> tuple[str, str]:
    manual = str(item.get("status") or "open").strip().lower()
    if manual in ("closed", "blocked"):
        reason = item.get("closed_reason") or item.get("blocked_reason") or ""
        return manual, f"manual {manual}: {reason}".strip()

    signals = item.get("signals") if isinstance(item.get("signals"), dict) else {}
    primary = str(item.get("corpus_slug") or "").strip()
    notes: list[str] = []

    media_globs = signals.get("media_globs") or []
    media_ok = any(glob_exists(str(g)) for g in media_globs)
    if media_ok:
        notes.append("media_glob")

    if not primary:
        if media_ok and manual == "held":
            return "held", "; ".join(notes)
        return manual if manual in ("partial", "held") else "open", "; ".join(notes) or "no corpus_slug"

    if primary not in slugs:
        notes.append(f"missing bundle {primary}")
        return "open", "; ".join(notes)

    ok, sub = bundle_has_substance(primary)
    if not ok:
        notes.append(f"thin bundle {primary}")
        return "partial", "; ".join(notes)

    if manual == "partial":
        return "partial", f"manual partial: {', '.join(sub)}"
    if signals.get("requires_pdf") and not bundle_has_canonical_pdf(primary):
        return "partial", f"no canonical pdf ({', '.join(sub)})"
    return "held", f"bundle {primary}: {', '.join(sub)}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Check acquisition queue against corpus.")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--actionable", action="store_true")
    args = parser.parse_args()

    data = load_queue()
    items: list[dict[str, Any]] = list(data.get("items") or [])
    slugs = corpus_slugs()
    report: list[dict[str, Any]] = []
    counts: dict[str, int] = {}

    for item in items:
        computed, check_notes = compute_item(item, slugs)
        manual = str(item.get("status") or "open")
        mismatch = manual not in ("closed", "blocked") and computed != manual
        row = {
            "id": item.get("id"),
            "title": item.get("title"),
            "status": manual,
            "computed_status": computed,
            "mismatch": mismatch,
            "check_notes": check_notes,
        }
        report.append(row)
        counts[computed] = counts.get(computed, 0) + 1
        if args.apply:
            item["computed_status"] = computed
            item["last_checked"] = _utc_now()
            item["check_notes"] = check_notes

    if args.apply:
        data["items"] = items
        data["last_queue_check"] = _utc_now()
        QUEUE_PATH.write_text(
            yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=1000),
            encoding="utf-8",
        )

    if args.json:
        print(json.dumps({"counts": counts, "items": report}, indent=2))
        return 0

    if args.actionable:
        pri_order = {"P0": 0, "P1": 1, "P2": 2, "P3": 3, "": 9}
        rows = [r for r in report if r["status"] in ("open", "partial", "blocked")]
        print(f"Actionable rows (manual status): {len(rows)}")
        for r in sorted(
            rows,
            key=lambda r: (
                pri_order.get(
                    str(next((x for x in items if x.get("id") == r["id"]), {}).get("priority") or ""),
                    9,
                ),
                r["id"] or "",
            ),
        ):
            it = next((x for x in items if x.get("id") == r["id"]), {})
            pr = it.get("priority") or "—"
            print(f"  [{pr}] {r['status']}: {r['id']} — {r['title']}")
        return 0

    by_manual: dict[str, int] = {}
    for item in items:
        st = str(item.get("status") or "open").lower()
        by_manual[st] = by_manual.get(st, 0) + 1

    print(f"Queue rows: {len(items)} — corpus bundles: {len(slugs)}")
    print(f"Manual status: {dict(sorted(by_manual.items()))}")
    print(f"If checker applied now: {dict(sorted(counts.items()))}")
    mismatches = [r for r in report if r["mismatch"]]
    if mismatches:
        print(f"\nWould differ from manual (informational): {len(mismatches)}")
        for r in mismatches[:20]:
            print(f"  {r['id']}: manual={r['status']} check={r['computed_status']} — {r['check_notes'][:100]}")
    if args.apply:
        print(f"\nWrote {QUEUE_PATH.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
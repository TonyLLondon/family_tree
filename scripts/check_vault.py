#!/usr/bin/env python3
"""Read-only report of gaps and errors across tree, people pages, corpus and source cards.

    check_vault.py                 summary
    check_vault.py --list CODE     every item for one check
    check_vault.py --direct        only items touching direct ancestors (tree and page checks)
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from geocode_places import NON_PLACE, is_mapped  # noqa: E402

ROOTS = ("I7", "I6")
LINK = re.compile(r"\]\(<?((?:[^()\s>]|\([^()\s]*\))+)>?(?:\s+\"[^\"]*\")?\)")

CHECKS = {
    # code: (level, description)
    "tree-link": ("error", "Tree: person and union references disagree"),
    "tree-date": ("error", "Tree: impossible ages or dates"),
    "tree-date-rough": ("gap", "Tree: odd ages that rest on an estimated year"),
    "page-missing": ("gap", "Direct ancestor with no person page"),
    "birthplace-missing": ("gap", "Direct ancestor with no birthplace in the tree"),
    "birthplace-unmapped": ("gap", "Birthplace the fan chart cannot colour"),
    "portrait-file": ("error", "Page names a portrait file that does not exist"),
    "portrait-unset": ("gap", "Page shows a portrait image but has no `portrait:` field"),
    "london-link": ("error", "London map link to a missing person page or table row"),
    "place-unmapped": ("gap", "Direct-ancestor place left off the map (run scripts/geocode_places.py)"),
    "tree-island": ("gap", "Group of people with no family link to the direct line"),
    "page-header": ("error", "Person page: header missing, unreadable or unknown tree ID"),
    "page-unsourced": ("gap", "Direct ancestor page with no corpus, source or media link"),
    "broken-link": ("error", "Markdown link to a file that does not exist"),
    "lost-picture": ("gap", "Converted text links to a picture that was never saved"),
    "file-missing": ("error", "source.yaml names a file that does not exist"),
    "file-changed": ("error", "Original file no longer matches its recorded fingerprint"),
    "pdf-not-kept": ("gap", "Source came from a PDF address but no PDF is held"),
    "bundle-yaml": ("error", "Corpus folder: source.yaml missing or unreadable"),
    "bundle-summary": ("gap", "Corpus folder with no reference.md"),
    "no-text": ("gap", "Holds a PDF or image but no transcription or extracted text"),
    "no-translation": ("gap", "Non-English transcription with no English translation"),
    "no-person": ("gap", "Corpus folder that no person page links to"),
    "one-way": ("gap", "reference.md names a person page that does not link back"),
}


def year(value) -> int | None:
    m = re.search(r"\b(1\d{3}|20\d\d)\b", str(value or ""))
    return int(m[1]) if m else None


def date_code(*persons) -> str:
    """An age problem involving an estimated year ("~1830") is a gap, not an error."""
    rough = any(str(p.get(k) or "").startswith("~") for p in persons for k in ("birthDate", "deathDate"))
    return "tree-date-rough" if rough else "tree-date"


def direct_line(people, unions) -> set[str]:
    seen, queue = set(), [r for r in ROOTS if r in people]
    while queue:
        pid = queue.pop()
        if pid in seen:
            continue
        seen.add(pid)
        union = unions.get(people[pid].get("birthUnionId") or "")
        if union:
            queue += [p for p in union["partnerIds"] if p in people]
    return seen


def chart_patterns(root: Path) -> list[re.Pattern]:
    """The place-name patterns the fan chart colours by, read from its source."""
    source = root / "web" / "lib" / "birthPlaceChartColors.ts"
    if not source.is_file():
        return []
    return [re.compile(m) for m in re.findall(r"/((?:\\.|[^/\\\n])+)/i?\.test\(n", source.read_text())]


def country_codes(root: Path) -> set[str]:
    """Countries the chart colours from the place lookup when no name rule matches."""
    source = (root / "web" / "lib" / "birthPlaceChartColors.ts").read_text()
    return {"gb", *re.findall(r'^  ([a-z]{2}): "\w+",', source, re.M)}


def load_yaml(path: Path):
    try:
        data = yaml.safe_load(path.read_text())
    except (OSError, yaml.YAMLError):
        return None
    return data if isinstance(data, dict) else None


def local_links(path: Path):
    text = re.sub(r"```.*?```", "", path.read_text(errors="replace"), flags=re.S)
    for target in LINK.findall(text):
        target = unquote(target.split("#")[0].split("?")[0])
        if target and not re.match(r"[a-z]+:|/", target):
            yield target, (path.parent / target).resolve()


def check(root: Path) -> tuple[list[tuple[str, str, str]], set[str]]:
    """Return (issues, direct-ancestor page paths). Each issue is (code, subject, detail)."""
    root = root.resolve()
    issues: list[tuple[str, str, str]] = []
    add = lambda code, subject, detail="": issues.append((code, subject, detail))
    rel = lambda p: p.relative_to(root).as_posix() if p.is_relative_to(root) else str(p)

    tree = json.loads((root / "family-tree.json").read_text())
    people, unions = tree["people"], tree["unions"]
    direct = direct_line(people, unions)
    direct_pages = {people[i]["personPage"] for i in direct if people[i].get("personPage")}
    patterns = chart_patterns(root)
    geo_file = root / "web" / "place-geo.json"
    geo = json.loads(geo_file.read_text()) if geo_file.is_file() else None

    # Living people need no record: born 1930 or later with no death date.
    living = {p.get("personPage") for p in people.values()
              if (year(p.get("birthDate")) or 0) >= 1930 and not p.get("deathDate")}

    for uid, union in unions.items():
        for key, back in (("partnerIds", "spouseUnionIds"), ("childIds", "birthUnionId")):
            for pid in union.get(key, []):
                value = people.get(pid, {}).get(back)
                if pid not in people or not (value == uid or isinstance(value, list) and uid in value):
                    add("tree-link", pid, f"{uid}.{key} is not matched by {back}")

    adjacent = collections.defaultdict(set)
    for union in unions.values():
        members = [p for p in union.get("partnerIds", []) + union.get("childIds", []) if p in people]
        for pid in members:
            adjacent[pid].update(members)
    reached: set[str] = set()
    for start in [*direct, *people]:  # the direct line first, so its group is not reported
        if start in reached:
            continue
        group, queue = [], [start]
        while queue:
            pid = queue.pop()
            if pid not in reached:
                reached.add(pid)
                group.append(pid)
                queue += adjacent[pid]
        if start not in direct:
            first = min(group, key=lambda p: (len(p), p))
            add("tree-island", first, f"{len(group)}: " + ", ".join(people[p].get("displayName", p) for p in sorted(group)[:4]))

    for pid, person in people.items():
        subject = person.get("personPage") or pid
        name = person.get("displayName", pid)
        born, died = year(person.get("birthDate")), year(person.get("deathDate"))
        if born and died and not 0 <= died - born <= 105:
            add(date_code(person), subject, f"{name}: lived {born}-{died}")
        union = unions.get(person.get("birthUnionId") or "")
        if person.get("birthUnionId") and (not union or pid not in union["childIds"]):
            add("tree-link", pid, f"birthUnionId {person['birthUnionId']} does not list this child")
        for parent_id in (union or {}).get("partnerIds", []):
            parent = people.get(parent_id)
            if not parent or not born:
                continue
            mother = parent.get("sex") == "F"
            pborn, pdied = year(parent.get("birthDate")), year(parent.get("deathDate"))
            if pborn and not 15 <= born - pborn <= (50 if mother else 75):
                add(date_code(person, parent), subject, f"{name} (b. {born}): {parent['displayName']} was {born - pborn}")
            if pdied and born > pdied + (0 if mother else 1):
                add(date_code(person, parent), subject, f"{name} born {born}, after {parent['displayName']} died {pdied}")
        if pid in direct and not (person.get("personPage") and (root / person["personPage"]).is_file()):
            add("page-missing", pid, name)
        place = (person.get("birthPlace") or "").strip()
        if pid in direct and not place:
            add("birthplace-missing", subject, name)
        elif (pid in direct and patterns and not any(r.search(place.lower()) for r in patterns)
              and (geo or {}).get(place, {}).get("cc") not in country_codes(root)):
            add("birthplace-unmapped", subject, f"{name}: {place}")
        if pid in direct and geo is not None:
            for key in ("birthPlace", "deathPlace", "burialPlace"):
                value = (person.get(key) or "").strip()
                if value and not NON_PLACE.match(value) and not is_mapped(value, geo):
                    add("place-unmapped", subject, f"{name}: {value}")
            for residence in person.get("residences", []):
                if not is_mapped(residence["place"], geo):
                    add("place-unmapped", subject, f"{name}: {residence['place']}")

    for page in sorted((root / "people").glob("*.md")):
        text = page.read_text(errors="replace")
        field = re.search(r'^portrait:\s*"?(.*?)"?\s*$', text.split("\n---", 1)[0], re.M)
        if field and not (root / field[1]).is_file():
            add("portrait-file", rel(page), field[1])
        elif not field and re.search(r"!\[[^\]]*\]\([^)]*portrait", text, re.I):
            add("portrait-unset", rel(page))

    for file in sorted((root / "sources" / "corpus").glob("*/household.json")):
        household, bundle = json.loads(file.read_text()), file.parent
        text = (bundle / "transcription.md").read_text() if (bundle / "transcription.md").is_file() else ""
        for key, slug in household.get("links", {}).items():
            if not (root / "people" / f"{slug}.md").is_file():
                add("london-link", bundle.name, f"people/{slug}.md")
            if f"| {key.rsplit(', ', 1)[0]} |" not in text:
                add("london-link", bundle.name, f"'{key}' is not in the transcription")

    cited: dict[str, set[str]] = collections.defaultdict(set)
    for page in sorted((root / "people").glob("*.md")):
        text = page.read_text(errors="replace")
        name = rel(page)
        for slug in re.findall(r"corpus/([^/)\s\]]+)", text):
            cited[slug].add(name)
        header = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if header:
            try:
                data = yaml.safe_load(header[1]) or {}
            except yaml.YAMLError:
                add("page-header", name, "header is not valid YAML")
                data = {}
            if data.get("treeId") and data["treeId"] not in people:
                add("page-header", name, f"treeId {data['treeId']} is not in the tree")
        elif name in direct_pages:
            add("page-header", name, "no header")
        if name in direct_pages and name not in living and not re.search(r"\]\([^)]*(corpus/|sources/|media/)", text):
            add("page-unsourced", name)

    markdown = {p for d in ("people", "sources", "stories", "topics") for p in (root / d).rglob("*.md")}
    for path in sorted(markdown):
        copied = path.name.startswith(("extracted.", "transcription", "translation"))
        for target, resolved in local_links(path):
            if resolved.is_dir() or resolved.is_file() and resolved.stat().st_size:
                continue
            if re.search(r"(^|/)_page_\d+_\w+\.(jpe?g|png)$", target):
                add("lost-picture", rel(path), target)
            elif not copied:  # text copied from a source may contain its own links
                add("broken-link", rel(path), target)

    corpus = root / "sources" / "corpus"
    for bundle in sorted(p for p in corpus.glob("*") if p.is_dir()):
        name = rel(bundle)
        files = [p for p in bundle.rglob("*") if p.is_file()]
        meta = load_yaml(bundle / "source.yaml")
        if meta is None:
            add("bundle-yaml", name)
            meta = {}
        held: list[Path] = [p for p in files if p.suffix.lower() in {".pdf", ".jpg", ".jpeg", ".png"}]

        listed = meta.get("files") if isinstance(meta.get("files"), dict) else {}
        fetches = [f for f in meta.get("fetches") or [] if isinstance(f, dict)]
        named = [v for v in listed.values() if isinstance(v, str)]
        named += [f["media_reference"] for f in fetches if isinstance(f.get("media_reference"), str)]
        for value in sorted(set(named)):
            if not re.search(r"\.[A-Za-z0-9]{2,5}$", value):
                continue
            if "*" in value and any(bundle.glob(value)):
                continue
            found = next((p for p in (bundle / value, root / value) if p.is_file()), None)
            if found:
                if found.suffix.lower() in {".pdf", ".jpg", ".jpeg", ".png"}:
                    held.append(found)
            else:
                add("file-missing", name, value)
        for fetch in fetches:
            ref, digest = fetch.get("media_reference"), fetch.get("sha256")
            if ref and digest and (root / ref).is_file():
                if hashlib.sha256((root / ref).read_bytes()).hexdigest() != digest:
                    add("file-changed", name, ref)

        remote = meta.get("remote") if isinstance(meta.get("remote"), dict) else {}
        if remote.get("primary_pdf_url") and not any(p.suffix.lower() == ".pdf" for p in held):
            add("pdf-not-kept", name, str(remote["primary_pdf_url"]))

        names = [p.name for p in files]
        transcripts = [p for p in files if p.name.startswith("transcription")]
        translated = any(n.startswith("translation") or n.endswith(".en.md") for n in names)
        if "reference.md" not in names:
            add("bundle-summary", name)
        if held and not transcripts and not any(n.startswith("extracted") for n in names):
            add("no-text", name)
        foreign = [p for p in transcripts if re.search(r"\.(fr|it|es|de|fa|ru|hy|ka|la|lv|et)\.md$", p.name)]
        if foreign and not translated:
            add("no-translation", name, foreign[0].name)
        if not cited[bundle.name]:
            add("no-person", name)
        ref = bundle / "reference.md"
        if ref.is_file():
            for _, resolved in local_links(ref):
                page = rel(resolved)
                if page.startswith("people/") and resolved.is_file() and page not in cited[bundle.name]:
                    add("one-way", name, page)

    return issues, direct_pages


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--list", choices=CHECKS, metavar="CODE")
    ap.add_argument("--direct", action="store_true")
    args = ap.parse_args()

    issues, direct_pages = check(args.root)
    if args.direct:
        issues = [i for i in issues if i[1] in direct_pages or i[0] in ("page-missing", "birthplace-missing", "birthplace-unmapped", "place-unmapped")]
    if args.list:
        for code, subject, detail in issues:
            if code == args.list:
                print(f"{subject}\t{detail}")
        return 0

    counts = collections.Counter(code for code, _, _ in issues)
    for level in ("error", "gap"):
        print(f"\n{level.upper()}S")
        for code, (lvl, text) in CHECKS.items():
            if lvl == level:
                print(f"  {counts[code]:5}  {code:15} {text}")
    return 1 if any(CHECKS[c][0] == "error" for c in counts) else 0


if __name__ == "__main__":
    sys.exit(main())

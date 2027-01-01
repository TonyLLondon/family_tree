#!/usr/bin/env python3
"""Shrink site copies of scans whose full-size original is held in media/originals/.

  .venv/bin/python scripts/shrink_site_copies.py --check            # list full-size copies
  .venv/bin/python scripts/shrink_site_copies.py media/docs/<dir>   # shrink them

Only touches an image under media/docs/ that is byte-identical to a file in
media/originals/, so the full-size scan is never lost. Skips images already
committed, because a second version would add to the repository. Never writes to
media/originals/. Policy: policies/site-image-copies.md
"""
import argparse
import hashlib
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ORIGINALS = ROOT / "media/originals"
DOCS = ROOT / "media/docs"
EXTS = {".jpg", ".jpeg"}
MAX_EDGE = 1800
QUALITY = 82
SMALL_ENOUGH = 500_000


def images(path: Path):
    files = [path] if path.is_file() else sorted(path.rglob("*"))
    return [f for f in files if f.is_file() and not f.is_symlink() and f.suffix.lower() in EXTS]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", type=Path, help="files or folders under media/docs/")
    ap.add_argument("--check", action="store_true", help="list what would shrink; change nothing")
    args = ap.parse_args()
    if not args.paths and not args.check:
        ap.error("name a file or folder, or use --check")

    held = defaultdict(list)
    for f in images(ORIGINALS):
        held[f.stat().st_size].append(f)

    listed = subprocess.run(["git", "ls-files", "-z", "--", "media/docs"], cwd=ROOT, capture_output=True, text=True, check=True)
    committed = {ROOT / name for name in listed.stdout.split("\0") if name}

    count = before = after = 0
    for target in args.paths or [DOCS]:
        target = target.resolve()
        if not target.is_relative_to(DOCS):
            sys.exit(f"{target} is not under media/docs/")
        if not target.exists():
            sys.exit(f"{target} does not exist")
        for f in images(target):
            size = f.stat().st_size
            if size <= SMALL_ENOUGH or size not in held or f in committed:
                continue
            digest = sha(f)
            if not any(sha(o) == digest for o in held[size]):
                continue
            count += 1
            before += size
            if args.check:
                print(f"{size / 1e6:5.1f} MB  {f.relative_to(ROOT)}")
                continue
            tmp = f.with_name(f.name + ".tmp")
            with Image.open(f) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((MAX_EDGE, MAX_EDGE))
                im.save(tmp, "JPEG", quality=QUALITY, optimize=True)
            if tmp.stat().st_size < size:
                os.replace(tmp, f)
            else:
                tmp.unlink()
            after += f.stat().st_size

    if args.check:
        print(f"{count} full-size copies, {before / 1e6:.0f} MB")
    else:
        print(f"{count} shrunk, {before / 1e6:.0f} MB to {after / 1e6:.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())

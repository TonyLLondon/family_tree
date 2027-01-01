---
slug: site-image-copies
status: approved
---

# Shrink scans as they are copied to the site

The full-size scan stays in `media/originals/`, on this machine. The copy in `media/docs/` is only for reading on the site, so it should be small.

- When a page cites a family scan, copy it from `media/originals/` to `media/docs/` and shrink it in the same piece of work, before it is committed:

  ```bash
  .venv/bin/python scripts/shrink_site_copies.py media/docs/<folder>
  ```

- The script makes the longest side 1,800 pixels at JPEG quality 82. A diary page comes out at about 250 KB.
- It changes a file only when an identical full-size copy is held in `media/originals/`. An image with no original there is left alone: file the original first.
- Transcribe from the original. Open a shrunk page to check that it can still be read. If small print is lost, copy the original back and keep that page full size.
- Images already in git stay as they are. A second version would make the repository bigger.
- Never shrink, overwrite or delete anything in `media/originals/`.
- `scripts/shrink_site_copies.py --check` lists the full-size copies that are left.

Related: [originals-retention.md](originals-retention.md).

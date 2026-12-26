#!/usr/bin/env python3
"""Harvest SAAGA PNG frames through browser-fleet (VAU session)."""
from __future__ import annotations

import argparse
import base64
import json
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

RUNNER = Path(__file__).resolve().parent
LEASE_FILE = RUNNER / ".ra_lease"
FLEET_DEFAULT = "http://127.0.0.1:9477"


def _read_lease() -> str:
    if LEASE_FILE.is_file():
        return LEASE_FILE.read_text(encoding="utf-8").strip()
    return ""


def _post(fleet: str, lease: str, path: str, payload: dict) -> dict:
    req = Request(
        f"{fleet.rstrip('/')}{path}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "X-Lease-Token": lease},
        method="POST",
    )
    with urlopen(req, timeout=300) as resp:
        return json.loads(resp.read())


DOWNLOAD_FN = r"""async function() {
  await new Promise(r => setTimeout(r, 700));
  const z = document.getElementById('zoom1');
  if (!z || !z.src) return {ok: false};
  const m = z.src.match(/img=([^&]+)/);
  const ir = await fetch(z.src, {credentials: 'include'});
  const buf = new Uint8Array(await ir.arrayBuffer());
  let s = '';
  for (let i = 0; i < buf.length; i += 0x8000) {
    s += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
  }
  return {ok: true, img: m && m[1], bytes: buf.length, b64: btoa(s)};
}"""

NEXT_URL_FN = r"""async function() {
  const u = new URL(location.href);
  const img = u.searchParams.get('img') || '';
  const m = img.match(/_(\d{5})_m\.png$/);
  const curNum = m ? parseInt(m[1], 10) : 1;
  const nimg = img.replace(/_\d{5}_m\.png$/, `_${String(curNum + 1).padStart(5, '0')}_m.png`);
  const href = [...document.querySelectorAll('a[href*="browser.php"]')]
    .map(a => a.href)
    .find(h => h.includes(nimg));
  return href ? {ok: true, href} : {ok: false, nimg};
}"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shc", required=True, help="AIS refcode, e.g. EAA.4918.1.1863")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--fleet", default=FLEET_DEFAULT)
    ap.add_argument("--lease", default="")
    ap.add_argument("--max-frames", type=int, default=40)
    args = ap.parse_args()

    lease = (args.lease or _read_lease()).strip()
    if not lease:
        print("Missing lease: save token to runner/.ra_lease", file=sys.stderr)
        sys.exit(1)

    args.out.mkdir(parents=True, exist_ok=True)
    purl = f"https://www.ra.ee/dgs/_purl.php?shc={args.shc}"

    try:
        _post(args.fleet, lease, "/v1/ops/navigate", {"url": purl, "wait_until": "load"})
    except (HTTPError, URLError, TimeoutError) as exc:
        print(f"navigate failed: {exc}", file=sys.stderr)
        sys.exit(1)

    saved = 0
    for page in range(1, args.max_frames + 1):
        try:
            r = _post(args.fleet, lease, "/v1/ops/evaluate", {"function": DOWNLOAD_FN})
        except (HTTPError, URLError, TimeoutError) as exc:
            print(f"evaluate failed page {page}: {exc}", file=sys.stderr)
            break
        v = r.get("value") or {}
        if not v.get("ok"):
            break
        name = f"frame-{page:03d}-{v['img']}"
        (args.out / name).write_bytes(base64.b64decode(v["b64"]))
        print(name, v["bytes"])
        saved += 1
        nr = _post(args.fleet, lease, "/v1/ops/evaluate", {"function": NEXT_URL_FN})
        nv = nr.get("value") or {}
        if not nv.get("ok"):
            break
        _post(args.fleet, lease, "/v1/ops/navigate", {"url": nv["href"], "wait_until": "load"})

    print(f"saved {saved} frames → {args.out}")


if __name__ == "__main__":
    main()
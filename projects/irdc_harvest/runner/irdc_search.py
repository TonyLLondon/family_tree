#!/usr/bin/env python3
"""
IRDC (archive.irdc.ir) search + record harvest for family_tree research.

Auth: browser-fleet MCP relay (default) or Cookie header in runner/.irdc_cookies.
Credentials: repo `.env` keys `IRDC_USERNAME` / `IRDC_PASSWORD`.

  .venv/bin/python scripts/irdc_search.py login --check
  .venv/bin/python scripts/irdc_search.py search -q اشتمپ --all-pages
  .venv/bin/python scripts/irdc_search.py record --id 01M5EM144KDJNF07Q75CG4EJ39
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import textwrap
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

try:
    import httpx
except ImportError:
    httpx = None  # type: ignore

RUNNER_DIR = Path(__file__).resolve().parent
REPO_ROOT = RUNNER_DIR.parents[2]
OUT_DIR = RUNNER_DIR / "out"
LEASE_FILE = RUNNER_DIR / ".irdc_lease"
COOKIE_FILE = RUNNER_DIR / ".irdc_cookies"

IRDC_ORIGIN = "https://archive.irdc.ir"
IRDC_LOGIN_URL = IRDC_ORIGIN + "/en/login"
FLEET_DEFAULT = "http://127.0.0.1:9477"
FLEET_PROFILE = "irdc"
FLEET_OWNER = "family-tree-irdc"
MCP_FLEET = ("mcpbundles", "local", "call", "browser-fleet")

# Ok to hardcode for local learning runs; override with IRDC_LEASE env.
IRDC_LEASE = ""

# Default Persian query — Etienne Stump press hits
DEFAULT_QUERY = "اشتمپ"

# From sources/corpus/irdc-eshtomp-press-search-2026/reference.md (life-bearing + gazette)
# Extra IDs from supplementary spelling/keyword search (see corpus reference.md)
SUPPLEMENT_RECORD_IDS = [
    "01M5F2RHTN9E7RC7YXWA0GEVS8",  # 1344 biography — باغ دکتر اشتومپ, Mahmoudieh
    "01M5F4ZCC075NKNNQJ0KNPMEVX",  # 1345 colleague memoir — Milcharski
    "01M5EP6WMJHXHHBFSNR0XRKMYV",  # 1351 WWI arrest
    # 01M5END… — FALSE POSITIVE: East German (اشتومپ), not dentist; omit from harvest batches
    "01M5F31CGXAY3TC8P28W4VWWCZ",  # gazette Irene — اشتوپ OCR
    "01M5ET1YVVC666K5GFQDD2R458",  # 1304 swimming — دکتر اشتوپ
    "01M5ENV2E8EENBD8RQZRB22HJW",  # Monsieur Varne memoir
    "01M4M6BP3V5DCHQ7EXNZBDNEAN",  # WWI — sent north with Asim Bey
]

DEFAULT_FOCUS_TERMS = [
    "اشتمپ",
    "اشتومپ",
    "اشتوپ",
    "استمپ",
    "Stump",
    "اتگین",
    "باغ دکتر",
    "باغ دکتر اشتومپ",
    "باغ دکتر اشتمپ",
    "محمودیه",
    "میلچارسکی",
    "استپانیان",
    "وارنه",
    "Varne",
    "ایرن مارگریت",
    "حصروراثت",
    "عاصم",
    "هالتر",
    "دندانپزشک اتریش",
    "دندانساز",
]

# Remaining اشتمپ index hits not in PRIORITY/SUPPLEMENT (see reference.md “Other hits”)
OTHER_HIT_RECORD_IDS = [
    "01M580YX6KSB5Y67SYZD7JTBJB",  # 1303/02/02 Pahlavi
    "01M5EVPQMJ3DSSGXEE5WCB9RYT",  # 1303 swimming
    "01M580RA8XXPF8Y3ZH3PCDQ2BG",  # 1307 Tufan
    "01M59FV2A3WVXYGGWPEMZWMDGE",  # 1309 Tashviq
    "01M4X4QQSJX8CCFHT031FEWZTC",  # 1321 Eqdam
    "01M52ZT5SAHPSX1EP7YHV72THN",  # 1327 gazette Shah formula
    "01M4SWSYVMYQG4TH6XVNBY9A65",  # 1346 Ettelaʿat
    "01M53059B7HD9J7V7N5QFR3K0S",  # 1351 Sepid o Siah quote
    "01M5F5Q58MRHVK1KREHS8AXKNR",  # 1353 Vahid
    "01M5F5VMQWB5MFB37AH96QBSHF",  # 1357 Gowhar
]

FLEET_CHROME_COOKIES = (
    Path.home() / ".browser-fleet/profiles/named/irdc/Default/Cookies"
)

PRIORITY_RECORD_IDS = [
    "01M57Y1E59NS8F7THDPN5VPW0B",  # 1304/08/22 boundary
    "01M5AJVNABDTRVG48ADCM7RAG9",  # 1304/05/22 boundary
    "01M4SXKYKJTPD4JXGQJYQ5WEYJ",  # 1306 notice
    "01M5AMVJZEC79MX2KPD8GS7M8Z",  # 1310 Ala al-Dowleh / طاق اشتمپ
    "01M5EWK129VPJBWMCTC7FR18A1",  # 1329 Mahmoudieh sale
    "01M5AMM1THD7YV9SKTJVGY0EC8",  # 1329 dentist bought
    "01M5EK5VAEAMJB6BQBAPCWQ6QY",  # 1330/12/17 Asr estate
    "01M5EPA2M9E6PX0ADGGWXQ1HQC",  # 1330/12/21 Irene gazette
    "01M5EM144KDJNF07Q75CG4EJ39",  # 1331/02/16 Iran estate 17150
    "01M4RQ9NFW5P5WJCXYPTFNWMN8",  # 1331/02/21 Irene gazette
]


def load_dotenv() -> None:
    env_path = REPO_ROOT / ".env"
    if not env_path.is_file():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def _mcp_fleet(tool: str, payload: dict[str, Any]) -> dict[str, Any]:
    proc = subprocess.run(
        [*MCP_FLEET, tool, json.dumps(payload)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(err or f"fleet {tool} failed")
    outer = json.loads(proc.stdout)
    inner = json.loads(outer["content_text"])
    if inner.get("ok") is False and inner.get("error"):
        err = inner["error"]
        msg = err.get("message") if isinstance(err, dict) else err
        raise RuntimeError(f"{tool}: {msg}")
    return inner


def fleet_acquire(*, owner: str = FLEET_OWNER, profile: str = FLEET_PROFILE) -> str:
    acq = _mcp_fleet(
        "fleet_acquire",
        {"owner": owner, "profile": profile, "new_window": False},
    )
    lease = str(acq.get("lease_token") or "").strip()
    if not lease:
        raise RuntimeError("fleet_acquire returned no lease_token")
    return lease


def fleet_release(lease: str) -> None:
    if lease.strip():
        try:
            _mcp_fleet("fleet_release", {"lease_token": lease.strip()})
        except RuntimeError:
            pass


def fleet_navigate(lease: str, url: str) -> None:
    _mcp_fleet(
        "fleet_navigate",
        {"lease_token": lease, "url": url, "wait_until": "load"},
    )


def fleet_evaluate(lease: str, function: str) -> Any:
    return _mcp_fleet(
        "fleet_evaluate",
        {"lease_token": lease, "function": function},
    ).get("value")


def _read_lease() -> str:
    for src in (
        os.environ.get("IRDC_LEASE", "").strip(),
        IRDC_LEASE.strip(),
        LEASE_FILE.read_text(encoding="utf-8").strip() if LEASE_FILE.is_file() else "",
        Path("/tmp/irdc-lease.txt").read_text(encoding="utf-8").strip()
        if Path("/tmp/irdc-lease.txt").is_file()
        else "",
    ):
        if src:
            # fm-browser-fleet acquire prints JSON; accept raw token or JSON line
            if src.startswith("{"):
                try:
                    return str(json.loads(src).get("lease_token") or "").strip()
                except json.JSONDecodeError:
                    pass
            return src
    return ""


def _read_cookie_header() -> str:
    if os.environ.get("IRDC_COOKIE"):
        return os.environ["IRDC_COOKIE"].strip()
    if COOKIE_FILE.is_file():
        lines = [
            ln.strip()
            for ln in COOKIE_FILE.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        if not lines:
            return ""
        raw = " ".join(lines)
        if raw.lower().startswith("cookie:"):
            raw = raw.split(":", 1)[1].strip()
        if "ravi_token=" not in raw and "=" not in raw:
            return ""
        return raw
    return ""


class IrdcClient:
    """HTTP or browser-fleet authenticated fetch against IRDC BFF."""

    def __init__(self, *, fleet_url: str = FLEET_DEFAULT, lease: str = "", cookie: str = ""):
        self.fleet_url = fleet_url.rstrip("/")
        self.lease = lease
        self.cookie = cookie
        self._http: httpx.Client | None = None
        if cookie and httpx:
            self._http = httpx.Client(
                base_url=IRDC_ORIGIN,
                headers={
                    "Cookie": cookie,
                    "Accept": "application/json",
                    "User-Agent": "family_tree/irdc_harvest",
                },
                timeout=120.0,
                follow_redirects=True,
            )

    @classmethod
    def auto(cls, fleet_url: str = FLEET_DEFAULT, prefer_fleet: bool = False) -> IrdcClient:
        cookie = _read_cookie_header()
        if cookie and not prefer_fleet:
            if not httpx:
                raise SystemExit("httpx required for cookie mode: pip install httpx")
            return cls(fleet_url=fleet_url, lease="", cookie=cookie)
        try:
            lease = ensure_session(acquire=True, login=True)
        except RuntimeError as exc:
            raise SystemExit(str(exc)) from exc
        return cls(fleet_url=fleet_url, lease=lease, cookie="")

    def close(self) -> None:
        if self._http:
            self._http.close()

    def get_json(self, path: str) -> Any:
        """path must start with /api/bff/…"""
        if self._http:
            r = self._http.get(path)
            r.raise_for_status()
            return r.json()
        return self._fleet_eval_fetch(path, expect_json=True)

    def get_bytes(self, url: str) -> tuple[int, bytes, str]:
        if url.startswith("/"):
            url = IRDC_ORIGIN + url
        if self._http:
            r = self._http.get(url)
            return r.status_code, r.content, r.headers.get("content-type", "")
        if not url.startswith(IRDC_ORIGIN):
            raise ValueError(f"Fleet relay only supports IRDC URLs: {url}")
        path_and_query = url[len(IRDC_ORIGIN) :]
        payload = self._fleet_eval_fetch(path_and_query, expect_json=False)
        if payload.get("status") != 200:
            raise RuntimeError(f"GET {url} → HTTP {payload.get('status')}")
        raw = base64.b64decode(payload["base64"])
        return 200, raw, payload.get("content_type", "")

    def _fleet_eval_fetch(self, path: str, *, expect_json: bool) -> Any:
        if not self.lease:
            raise RuntimeError("Fleet lease missing")
        # path is /api/... or /iiif/... with optional query
        path_json = json.dumps(path)
        if expect_json:
            fn = f"""async function() {{
  const r = await fetch({path_json}, {{credentials: "include"}});
  const ct = r.headers.get("content-type") || "";
  if (!ct.includes("json")) {{
    const t = await r.text();
    return {{status: r.status, error: "not json", body: t.slice(0, 500)}};
  }}
  return {{status: r.status, json: await r.json()}};
}}"""
        else:
            fn = f"""async function() {{
  const r = await fetch({path_json}, {{credentials: "include"}});
  const buf = await r.arrayBuffer();
  const bytes = new Uint8Array(buf);
  let bin = "";
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {{
    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
  }}
  return {{
    status: r.status,
    base64: btoa(bin),
    content_type: r.headers.get("content-type") || ""
  }};
}}"""
        last_value: dict[str, Any] = {}
        for attempt in range(5):
            value = fleet_evaluate(self.lease, fn) or {}
            if not isinstance(value, dict):
                raise RuntimeError(f"Fleet evaluate returned non-object: {value!r}")
            last_value = value
            status = int(value.get("status") or 0)
            err_json = value.get("json") if isinstance(value.get("json"), dict) else {}
            err_codes = [
                str(item.get("code") or "")
                for item in (err_json.get("errors") or [])
                if isinstance(item, dict)
            ]
            if status == 429 and "person_check_required" in err_codes:
                raise RuntimeError(
                    f"{path} → HTTP 429 person_check_required. "
                    "Open https://archive.irdc.ir/en/panel/account/person-check "
                    "in the irdc fleet profile, answer the six-digit picture, then retry."
                )
            if status == 429 and attempt < 4:
                wait = 8 * (attempt + 1)
                print(f"IRDC 429 on {path}; retry in {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            if status >= 400:
                raise RuntimeError(f"{path} → HTTP {status}: {value}")
            if expect_json:
                payload = value.get("json")
                if payload is None:
                    raise RuntimeError(f"{path} → empty JSON payload: {value}")
                return payload
            return value
        raise RuntimeError(f"{path} → HTTP {last_value.get('status')}: {last_value}")


def ocr_blocks_to_text(blocks: list[dict[str, Any]]) -> str:
    parts: list[str] = []
    for block in blocks:
        text = (block.get("text") or "").strip()
        if text:
            parts.append(text)
    return "\n\n".join(parts)


def parse_focus_terms(raw: str | None) -> list[str]:
    if not raw:
        return []
    if raw.strip() in ("*", "all", "none"):
        return [] if raw.strip() == "none" else []
    return [t.strip() for t in raw.split(",") if t.strip()]


def text_matches_focus(text: str, terms: list[str]) -> bool:
    if not terms:
        return True
    return any(t in text for t in terms)


def cap_query_from_thumb(thumb: str) -> str:
    if "?" not in thumb:
        return ""
    return thumb.split("?", 1)[1]


def download_page_image(
    client: IrdcClient,
    *,
    thumb: str,
    iiif: str,
    img_path: Path,
    large: bool,
) -> tuple[bool, int]:
    """Return (ok, byte_size). Tries IIIF; falls back to preview thumbnail."""
    if img_path.is_file() and img_path.stat().st_size > 1000:
        return True, img_path.stat().st_size

    cap = cap_query_from_thumb(thumb)
    urls: list[str] = []
    if iiif:
        size = "full/max/0" if large else "full/!2000,2000/0"
        u = f"{iiif}/{size}/default.jpg"
        if cap:
            u += "?" + cap
        urls.append(u)
    if thumb:
        urls.append(thumb)

    for url in urls:
        try:
            status, data, _ = client.get_bytes(url)
        except Exception:
            continue
        if status == 200 and len(data) > 500:
            img_path.write_bytes(data)
            return True, len(data)
    return False, 0


def fetch_all_content_files(client: IrdcClient, record_id: str) -> dict[str, Any]:
    """Follow BFF cursor pagination (100 files per page)."""
    merged: list[dict[str, Any]] = []
    path: str | None = f"/api/bff/content-items/{record_id}/files"
    last_meta: dict[str, Any] = {}
    while path:
        payload = client.get_json(path)
        merged.extend(payload.get("data") or [])
        last_meta = payload.get("meta") or {}
        cursor = last_meta.get("next_cursor")
        path = (
            f"/api/bff/content-items/{record_id}/files?cursor={quote(cursor, safe='')}"
            if cursor
            else None
        )
    return {"data": merged, "meta": {**last_meta, "fetched_count": len(merged)}}


def record_pages_count(item_payload: dict[str, Any]) -> int:
    data = item_payload.get("data") or {}
    attrs = data.get("attributes") or {}
    try:
        return int(attrs.get("pages_count") or 0)
    except (TypeError, ValueError):
        return 0


def record_already_harvested(out_root: Path, expected_pages: int) -> bool:
    images_dir = out_root / "images"
    if not images_dir.is_dir():
        return False
    jpgs = [p for p in images_dir.glob("*.jpg") if p.stat().st_size > 1000]
    if not jpgs:
        return False
    manifest = out_root / "manifest.json"
    if not manifest.is_file():
        return len(jpgs) >= max(1, min(expected_pages, 4) if expected_pages else 1)
    try:
        m = json.loads(manifest.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return len(jpgs) >= 1
    pages = m.get("pages") or []
    saved = [p for p in pages if p.get("saved", True) and p.get("image")]
    if not saved:
        return len(jpgs) >= max(1, min(expected_pages, 4) if expected_pages else 1)
    images_ok = sum(
        1
        for p in saved
        if (out_root / p["image"]).is_file()
        and (out_root / p["image"]).stat().st_size > 1000
    )
    return images_ok >= len(saved)


def search_params(q: str, page: int, per_page: int, *, oldest_first: bool = False) -> str:
    order = "sort=date&direction=asc" if oldest_first else "sort=relevance&direction=desc"
    return f"/api/bff/search?q={quote(q)}&page={page}&per_page={per_page}&{order}"


def run_search(client: IrdcClient, args: argparse.Namespace) -> None:
    q = args.q or DEFAULT_QUERY
    per_page = args.per_page
    pages: list[dict[str, Any]] = []
    page = args.page
    last_page = page

    while True:
        path = search_params(q, page, per_page, oldest_first=args.oldest_first)
        payload = client.get_json(path)
        pages.append({"page": page, "payload": payload})
        meta = payload.get("meta") or {}
        last_page = int(meta.get("last_page") or meta.get("total_pages") or page)
        total = meta.get("total")
        print(f"search page {page}/{last_page} — total={total}", file=sys.stderr)
        if not args.all_pages or page >= last_page:
            break
        page += 1
        if args.sleep:
            time.sleep(args.sleep)

    slug = re.sub(r"[^\w\u0600-\u06ff-]+", "-", q).strip("-") or "query"
    out_path = Path(args.output) if args.output else OUT_DIR / f"search-{slug}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps({"query": q, "pages": pages}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(out_path)


def run_record(client: IrdcClient, args: argparse.Namespace) -> None:
    record_id = args.id.strip()
    out_root = Path(args.output) if args.output else OUT_DIR / record_id
    out_root.mkdir(parents=True, exist_ok=True)

    focus_terms = parse_focus_terms(getattr(args, "focus", None))
    if getattr(args, "use_default_focus", False) and not focus_terms:
        focus_terms = list(DEFAULT_FOCUS_TERMS)

    item = client.get_json(f"/api/bff/content-items/{record_id}")
    pages_count = record_pages_count(item)
    if getattr(args, "skip_existing", False) and record_already_harvested(out_root, pages_count):
        print(f"skip (already harvested): {out_root}", file=sys.stderr)
        print(out_root)
        return

    (out_root / "content-item.json").write_text(
        json.dumps(item, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    files_payload = fetch_all_content_files(client, record_id)
    (out_root / "files.json").write_text(
        json.dumps(files_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    files = files_payload.get("data") or []

    images_dir = out_root / "images"
    ocr_dir = out_root / "ocr"
    images_dir.mkdir(exist_ok=True)
    ocr_dir.mkdir(exist_ok=True)

    manifest_pages: list[dict[str, Any]] = []
    hit_page_numbers: set[int] = set()

    # Pass 1: OCR scan when focusing large issues
    page_texts: dict[int, str] = {}
    if focus_terms:
        for fmeta in files:
            reader = (fmeta.get("meta") or {}).get("reader") or {}
            page_no = reader.get("page_number") or reader.get("ordinal")
            ocr_file = reader.get("ocr_file")
            if not isinstance(page_no, int) or not ocr_file:
                continue
            ocr_payload = client.get_json(f"/api/bff/files/{ocr_file}/ocr-words")
            ocr_text = ocr_blocks_to_text(ocr_payload.get("blocks") or [])
            page_texts[page_no] = ocr_text
            if text_matches_focus(ocr_text, focus_terms):
                hit_page_numbers.add(page_no)
            if args.sleep:
                time.sleep(args.sleep * 0.5)
        if not hit_page_numbers:
            print(
                "  WARN: focus scan matched 0 pages — saving none (widen --focus)",
                file=sys.stderr,
            )
        ctx = int(getattr(args, "focus_context", 0) or 0)
        if ctx and hit_page_numbers:
            expanded: set[int] = set()
            for p in hit_page_numbers:
                for d in range(-ctx, ctx + 1):
                    expanded.add(p + d)
            hit_page_numbers = expanded

    if focus_terms and page_texts and not hit_page_numbers:
        for page_no in sorted(page_texts):
            manifest_pages.append(
                {
                    "page_number": page_no,
                    "saved": False,
                    "skipped": "focus_no_hits",
                    "ocr_chars": len(page_texts[page_no]),
                }
            )
        (out_root / "manifest.json").write_text(
            json.dumps(
                {
                    "record_id": record_id,
                    "pages_count": pages_count,
                    "focus_terms": focus_terms,
                    "hit_pages": [],
                    "pages": manifest_pages,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        print(out_root)
        return

    if focus_terms and hit_page_numbers:
        file_list = [
            f
            for f in files
            if isinstance(
                ((f.get("meta") or {}).get("reader") or {}).get("page_number"),
                int,
            )
            and ((f.get("meta") or {}).get("reader") or {}).get("page_number")
            in hit_page_numbers
        ]
        for fmeta in files:
            reader = (fmeta.get("meta") or {}).get("reader") or {}
            pn = reader.get("page_number")
            if isinstance(pn, int) and pn not in hit_page_numbers:
                manifest_pages.append(
                    {"page_number": pn, "saved": False, "skipped": "no_focus_match"}
                )
    else:
        file_list = files

    for fmeta in file_list:
        attrs = fmeta.get("attributes") or {}
        reader = (fmeta.get("meta") or {}).get("reader") or {}
        page_no = reader.get("page_number") or reader.get("ordinal") or attrs.get("sequence")
        file_id = fmeta.get("id")
        ocr_file = reader.get("ocr_file")
        thumb = attrs.get("thumbnail_url") or ""
        iiif = reader.get("iiif_service") or ""

        ocr_text = ""
        if isinstance(page_no, int):
            ocr_path = ocr_dir / f"page-{page_no:03d}.txt"
        else:
            ocr_path = ocr_dir / f"{file_id}.txt"
        if ocr_file:
            if isinstance(page_no, int) and page_no in page_texts:
                ocr_text = page_texts[page_no]
            else:
                ocr_payload = client.get_json(f"/api/bff/files/{ocr_file}/ocr-words")
                if not getattr(args, "no_ocr_json", False):
                    (ocr_dir / f"{ocr_file}.json").write_text(
                        json.dumps(ocr_payload, ensure_ascii=False, indent=2),
                        encoding="utf-8",
                    )
                blocks = ocr_payload.get("blocks") or []
                ocr_text = ocr_blocks_to_text(blocks)
            if ocr_text:
                ocr_path.write_text(ocr_text, encoding="utf-8")
            if focus_terms and not text_matches_focus(ocr_text, focus_terms):
                manifest_pages.append(
                    {
                        "page_number": page_no,
                        "saved": False,
                        "skipped": "no_focus_match",
                        "ocr_chars": len(ocr_text),
                    }
                )
                continue

        img_name = (
            f"page-{page_no:03d}.jpg"
            if isinstance(page_no, int)
            else f"{file_id}.jpg"
        )
        img_path = images_dir / img_name
        ok_img, img_bytes = (False, 0)
        if thumb or iiif:
            ok_img, img_bytes = download_page_image(
                client,
                thumb=thumb,
                iiif=iiif,
                img_path=img_path,
                large=bool(focus_terms),
            )

        entry: dict[str, Any] = {
            "page_number": page_no,
            "display_file_id": file_id,
            "ocr_file_id": ocr_file,
            "saved": True,
            "image": str(img_path.relative_to(out_root)) if ok_img else None,
            "image_bytes": img_bytes,
            "image_ok": ok_img,
            "ocr_text_path": str(ocr_path.relative_to(out_root)) if ocr_path.is_file() else None,
            "ocr_chars": len(ocr_text),
            "eshtomp_in_ocr": bool(
                re.search(r"اشت[وُ]?مپ|اشتمپ|اشتوپ", ocr_text)
            ),
        }
        manifest_pages.append(entry)
        print(
            f"  page {page_no}: ocr={len(ocr_text)} img={img_bytes} eshtomp={entry['eshtomp_in_ocr']}",
            file=sys.stderr,
        )
        if args.sleep:
            time.sleep(args.sleep)

    (out_root / "manifest.json").write_text(
        json.dumps(
            {
                "record_id": record_id,
                "pages_count": pages_count,
                "focus_terms": focus_terms or None,
                "hit_pages": sorted(hit_page_numbers) if hit_page_numbers else None,
                "pages": manifest_pages,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(out_root)


def run_verify_images(args: argparse.Namespace) -> None:
    root = Path(args.output) if args.output else OUT_DIR
    problems: list[str] = []
    ok_count = 0
    for manifest_path in sorted(root.glob("*/manifest.json")):
        record_id = manifest_path.parent.name
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
        for p in m.get("pages") or []:
            if not p.get("saved"):
                continue
            rel = p.get("image")
            if not rel:
                problems.append(f"{record_id} page {p.get('page_number')}: no image path")
                continue
            ip = manifest_path.parent / rel
            if not ip.is_file():
                problems.append(f"{record_id} page {p.get('page_number')}: missing {rel}")
            elif ip.stat().st_size < 1000:
                problems.append(
                    f"{record_id} page {p.get('page_number')}: tiny image ({ip.stat().st_size} B)"
                )
            else:
                ok_count += 1
    print(f"OK images: {ok_count}")
    if problems:
        print(f"Problems: {len(problems)}", file=sys.stderr)
        for line in problems[:40]:
            print(line, file=sys.stderr)
        if len(problems) > 40:
            print(f"... and {len(problems) - 40} more", file=sys.stderr)
        sys.exit(1)


def run_batch_priority(client: IrdcClient, args: argparse.Namespace) -> None:
    ids = list(args.ids) if args.ids else list(PRIORITY_RECORD_IDS)
    if getattr(args, "supplement", False) and not args.ids:
        ids.extend(SUPPLEMENT_RECORD_IDS)
    if getattr(args, "other_hits", False) and not args.ids:
        ids.extend(OTHER_HIT_RECORD_IDS)
    
    focus_if_gt = int(getattr(args, "focus_if_pages_gt", 0) or 0)
    default_focus_flag = getattr(args, "default_focus", False)

    lease = _read_lease()
    fleet_url = args.fleet_url

    for rid in ids:
        print(f"=== {rid} ===", file=sys.stderr)
        if lease:
            try:
                _fleet_heartbeat(lease, fleet_url)
            except (HTTPError, OSError):
                pass
        use_focus: str | None = getattr(args, "focus", None)
        use_default_focus = default_focus_flag
        if focus_if_gt and not use_focus:
            try:
                item = client.get_json(f"/api/bff/content-items/{rid}")
                if record_pages_count(item) > focus_if_gt:
                    use_default_focus = True
                    print(
                        f"  focus mode (pages > {focus_if_gt})",
                        file=sys.stderr,
                    )
            except Exception as exc:
                print(f"  warn: could not read page count: {exc}", file=sys.stderr)

        ns = argparse.Namespace(
            id=rid,
            output=None,
            sleep=args.sleep,
            focus=use_focus,
            use_default_focus=use_default_focus,
            focus_context=getattr(args, "focus_context", 1),
            skip_existing=getattr(args, "skip_existing", False),
            no_ocr_json=getattr(args, "no_ocr_json", False),
        )
        try:
            run_record(client, ns)
        except Exception as exc:
            print(f"ERROR {rid}: {exc}", file=sys.stderr)
            if "person_check_required" in str(exc):
                print("Stopping batch: IRDC person-check required.", file=sys.stderr)
                break
        if args.sleep:
            time.sleep(args.sleep)


def run_check(client: IrdcClient, args: argparse.Namespace) -> None:
    payload = client.get_json("/api/bff/auth/user")
    user = (payload.get("user") or {}).get("data") or {}
    attrs = user.get("attributes") or {}
    name = attrs.get("name") or attrs.get("username") or "?"
    print(f"OK — signed in as {name} ({attrs.get('email', '')})")
    path = search_params(DEFAULT_QUERY, 1, 1)
    search = client.get_json(path)
    total = (search.get("meta") or {}).get("total")
    print(f"Search «{DEFAULT_QUERY}» total={total}")
    if args.verbose:
        print(json.dumps(payload, ensure_ascii=False, indent=2))


def _fleet_heartbeat(lease: str, fleet_url: str = FLEET_DEFAULT) -> None:
    del fleet_url
    try:
        _mcp_fleet("fleet_status", {"lease_token": lease})
    except RuntimeError:
        pass


def _fleet_navigate(lease: str, url: str, fleet_url: str = FLEET_DEFAULT) -> None:
    del fleet_url
    fleet_navigate(lease, url)


def _try_mint_cookie_header_from_profile() -> str:
    """Optional: decrypt fleet Chrome cookies via macOS Keychain (see token-mint --try-keychain)."""
    return ""


def _try_mint_cookie_header_keychain() -> str:
    """
    Read archive.irdc.ir cookies from the fleet Chrome sqlite DB.
    Triggers macOS Keychain prompts for 'Chrome Safe Storage' — avoid in automation.
    Often returns empty ravi_token on Chrome v11+ anyway.
    """
    if not FLEET_CHROME_COOKIES.is_file():
        return ""
    try:
        import pycookiecheat  # type: ignore
    except ImportError:
        print("pycookiecheat not installed; skip keychain cookie export", file=sys.stderr)
        return ""
    try:
        jar = pycookiecheat.chrome_cookies(
            "https://archive.irdc.ir/",
            cookie_file=str(FLEET_CHROME_COOKIES),
        )
    except OSError as exc:
        print(f"keychain cookie read failed: {exc}", file=sys.stderr)
        return ""
    parts = [f"{k}={v}" for k, v in jar.items() if v]
    return "; ".join(parts)


def _harvest_auth_via_fleet(lease: str, fleet_url: str) -> dict[str, Any]:
    del fleet_url
    fn = """async function() {
  const r = await fetch("/api/bff/auth/user", {credentials: "include"});
  let json = null;
  try { json = await r.json(); } catch (e) { json = null; }
  return {status: r.status, json};
}"""
    value = fleet_evaluate(lease, fn) or {}
    if not isinstance(value, dict):
        raise RuntimeError(f"auth probe returned {value!r}")
    return value


def _login_form_js(username: str, password: str) -> str:
    return f"""() => {{
      function setVal(el, value) {{
        if (!el) return false;
        const desc = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'value');
        if (desc && desc.set) desc.set.call(el, value);
        el.dispatchEvent(new Event('input', {{ bubbles: true }}));
        el.dispatchEvent(new Event('change', {{ bubbles: true }}));
        return true;
      }}
      const u = document.querySelector('input[name=login]')
        || document.querySelector('input[autocomplete=username]')
        || document.querySelector('input[type=text]');
      const p = document.querySelector('input[name=password]')
        || document.querySelector('input[type=password]');
      const okU = setVal(u, {json.dumps(username)});
      const okP = setVal(p, {json.dumps(password)});
      const btn = [...document.querySelectorAll('button')].find(b =>
        /sign in|log in|ورود/i.test((b.innerText || ''))
      );
      if (btn) btn.click();
      else document.querySelector('form')?.requestSubmit();
      return {{ okU, okP, clicked: !!btn, href: location.href }};
    }}"""


def login_via_fleet(lease: str) -> dict[str, Any]:
    load_dotenv()
    user = os.environ.get("IRDC_USERNAME", "").strip()
    pwd = os.environ.get("IRDC_PASSWORD", "").strip()
    if not user or not pwd:
        raise RuntimeError("IRDC_USERNAME and IRDC_PASSWORD required in .env")
    fleet_navigate(lease, IRDC_ORIGIN + "/en/")
    probe = _harvest_auth_via_fleet(lease, FLEET_DEFAULT)
    if probe.get("status") == 200:
        return probe
    fleet_navigate(lease, IRDC_LOGIN_URL)
    time.sleep(1.0)
    filled = fleet_evaluate(lease, _login_form_js(user, pwd)) or {}
    if not filled.get("okU") or not filled.get("okP"):
        raise RuntimeError(f"IRDC login form fill failed: {filled}")
    for _ in range(12):
        time.sleep(1.0)
        fleet_navigate(lease, IRDC_ORIGIN + "/en/")
        probe = _harvest_auth_via_fleet(lease, FLEET_DEFAULT)
        if probe.get("status") == 200:
            return probe
    raise RuntimeError("IRDC login did not produce a signed-in session")


def ensure_session(*, acquire: bool = True, login: bool = True) -> str:
    lease = ""
    if acquire:
        lease = fleet_acquire()
    else:
        lease = _read_lease()
    if not lease:
        raise RuntimeError("No IRDC fleet lease")
    try:
        fleet_navigate(lease, IRDC_ORIGIN + "/en/")
        probe = _harvest_auth_via_fleet(lease, FLEET_DEFAULT)
    except RuntimeError:
        if LEASE_FILE.is_file():
            LEASE_FILE.unlink()
        lease = fleet_acquire()
        fleet_navigate(lease, IRDC_ORIGIN + "/en/")
        probe = _harvest_auth_via_fleet(lease, FLEET_DEFAULT)
    if probe.get("status") != 200:
        if not login:
            raise RuntimeError("IRDC session is logged out")
        probe = login_via_fleet(lease)
    LEASE_FILE.write_text(lease + "\n", encoding="utf-8")
    user = ((probe.get("json") or {}).get("user") or {}).get("data") or {}
    username = (user.get("attributes") or {}).get("username") or "?"
    print(f"IRDC session OK user={username}", file=sys.stderr)
    return lease


def run_token_fleet(args: argparse.Namespace) -> None:
    lease = (args.lease or _read_lease()).strip()
    if not lease and Path("/tmp/irdc-lease.txt").is_file():
        lease = _read_lease()
    if not lease:
        print(
            textwrap.dedent(
                """\
                ERROR: Pass --lease, set IRDC_LEASE, or run:
                  fm-browser-fleet.sh acquire --owner family-tree-etienne --profile irdc
                and save lease_token to runner/.irdc_lease"""
            ),
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        probe = _harvest_auth_via_fleet(lease, args.fleet_url)
    except (HTTPError, OSError, RuntimeError) as exc:
        print(f"ERROR: fleet auth probe failed: {exc}", file=sys.stderr)
        sys.exit(1)

    status = probe.get("status")
    if status != 200:
        print(
            f"ERROR: /api/bff/auth/user → {status}. Log into archive.irdc.ir in fleet profile irdc.",
            file=sys.stderr,
        )
        sys.exit(1)

    user = ((probe.get("json") or {}).get("user") or {}).get("data") or {}
    username = (user.get("attributes") or {}).get("username") or "?"

    if args.write:
        LEASE_FILE.write_text(lease + "\n", encoding="utf-8")
        print(f"Wrote lease to {LEASE_FILE} (user={username})")
        readme = (
            "# Optional: paste DevTools Cookie header for httpx mode (no fleet per request).\n"
            "# ravi_token=…; RAVI_LOCALE=…\n"
        )
        if not COOKIE_FILE.is_file():
            COOKIE_FILE.write_text(readme, encoding="utf-8")
            print(f"Created stub {COOKIE_FILE} — paste Cookie header if you want HTTP mode.")
    else:
        print(f"Fleet lease OK for user={username}")

    if args.check:
        global IRDC_LEASE
        IRDC_LEASE = lease
        client = IrdcClient(fleet_url=args.fleet_url, lease=lease)
        run_check(client, argparse.Namespace(verbose=False))


def run_login(args: argparse.Namespace) -> None:
    try:
        lease = ensure_session(acquire=True, login=True)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    if args.check:
        client = IrdcClient(fleet_url=args.fleet_url, lease=lease)
        try:
            run_check(client, argparse.Namespace(verbose=False))
        finally:
            client.close()


def run_token_mint(args: argparse.Namespace) -> None:
    """Refresh fleet lease, warm IRDC session, attempt cookie export, write local auth files."""
    fleet_url = args.fleet_url
    lease = (args.lease or _read_lease()).strip()
    if args.acquire or not lease:
        try:
            lease = fleet_acquire()
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            raise SystemExit(
                "browser-fleet acquire failed — see research/browser-fleet.md"
            ) from exc

    try:
        _fleet_navigate(lease, IRDC_ORIGIN + "/en/", fleet_url)
        _fleet_heartbeat(lease, fleet_url)
        probe = _harvest_auth_via_fleet(lease, fleet_url)
        if probe.get("status") != 200:
            probe = login_via_fleet(lease)
    except (HTTPError, OSError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    if probe.get("status") != 200:
        print(
            "ERROR: not logged into archive.irdc.ir in profile irdc.",
            file=sys.stderr,
        )
        raise SystemExit(1)

    user = ((probe.get("json") or {}).get("user") or {}).get("data") or {}
    attrs = user.get("attributes") or {}
    username = attrs.get("username") or "?"

    LEASE_FILE.write_text(lease + "\n", encoding="utf-8")
    print(f"Wrote {LEASE_FILE} (user={username})")

    cookie_header = ""
    if getattr(args, "try_keychain", False):
        print(
            "Trying Keychain cookie decrypt (may popup)…",
            file=sys.stderr,
        )
        cookie_header = _try_mint_cookie_header_keychain()
    if cookie_header and "ravi_token=" in cookie_header:
        COOKIE_FILE.write_text(cookie_header + "\n", encoding="utf-8")
        print(f"Wrote {COOKIE_FILE} ({len(cookie_header)} chars, httpx mode)")
    else:
        lines = [
            "# mint: fleet-only — ravi_token is HttpOnly / Chrome v11 decrypt failed.",
            "# Harvest uses runner/.irdc_lease + browser-fleet evaluate relay.",
            f"# user={username} minted={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}",
        ]
        COOKIE_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Cookie file is fleet stub (use lease relay). See {COOKIE_FILE}")

    session_meta = RUNNER_DIR / ".irdc_session.json"
    session_meta.write_text(
        json.dumps(
            {
                "mode": "fleet" if not cookie_header else "cookie",
                "user": username,
                "lease_file": str(LEASE_FILE.relative_to(RUNNER_DIR.parent)),
                "minted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    if args.check:
        global IRDC_LEASE
        IRDC_LEASE = lease
        client = IrdcClient(fleet_url=fleet_url, lease=lease)
        run_check(client, argparse.Namespace(verbose=False))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="IRDC press archive search & harvest (Etienne Stump / اشتمپ focus).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(
            f"""\
            Examples:
              %(prog)s login --check
              %(prog)s token-mint --acquire --check
              %(prog)s search -q {DEFAULT_QUERY} --all-pages
              %(prog)s record --id {PRIORITY_RECORD_IDS[0]}
              %(prog)s batch-priority
            """
        ),
    )
    p.add_argument(
        "--fleet-url",
        default=os.environ.get("FLEET_URL", FLEET_DEFAULT),
        help="browser-fleet API base (default 127.0.0.1:9477)",
    )
    p.add_argument(
        "--via-fleet",
        action="store_true",
        help="Force fleet relay even if .irdc_cookies exists",
    )
    p.add_argument("--sleep", type=float, default=0.35, help="Pause between requests")

    sub = p.add_subparsers(dest="cmd", required=True)

    tf = sub.add_parser("token-fleet", help="Save fleet lease; verify IRDC login tab")
    tf.add_argument("--lease", help="Lease token from fm-browser-fleet acquire")
    tf.add_argument("--write", action="store_true", help="Write runner/.irdc_lease")
    tf.add_argument("--check", action="store_true", help="Run check after harvest")
    tf.set_defaults(func=run_token_fleet)

    lg = sub.add_parser("login", help="Acquire fleet lease and sign in from .env")
    lg.add_argument("--check", action="store_true", help="Run check after login")
    lg.set_defaults(func=run_login)

    tm = sub.add_parser(
        "token-mint",
        help="Acquire fleet lease, warm IRDC tab, write .irdc_lease (+ cookie stub)",
    )
    tm.add_argument("--lease", help="Existing lease token")
    tm.add_argument(
        "--acquire",
        action="store_true",
        help="Acquire a browser-fleet lease if none is stored",
    )
    tm.add_argument("--check", action="store_true", help="Run check after mint")
    tm.add_argument(
        "--try-keychain",
        action="store_true",
        help="Attempt pycookiecheat export (macOS Keychain popups; usually not needed)",
    )
    tm.set_defaults(func=run_token_mint)

    ck = sub.add_parser("check", help="Verify session + search count")
    ck.add_argument("-v", "--verbose", action="store_true")
    ck.set_defaults(func=lambda a: None)

    sr = sub.add_parser("search", help="Run BFF search")
    sr.add_argument("-q", "--q", default=DEFAULT_QUERY)
    sr.add_argument("--page", type=int, default=1)
    sr.add_argument("--per-page", type=int, default=20)
    sr.add_argument("--oldest-first", action="store_true", help="Sort by issue date, earliest first")
    sr.add_argument("--all-pages", action="store_true")
    sr.add_argument("-o", "--output")
    sr.set_defaults(func=lambda a: None)

    rec = sub.add_parser("record", help="Download one content-item OCR + previews")
    rec.add_argument("--id", required=True)
    rec.add_argument("-o", "--output")
    rec.add_argument(
        "--focus",
        help="Comma-separated OCR substrings; only matching pages saved (use 'none' for all)",
    )
    rec.add_argument(
        "--default-focus",
        action="store_true",
        help=f"Use built-in focus terms: {', '.join(DEFAULT_FOCUS_TERMS[:6])}…",
    )
    rec.add_argument("--focus-context", type=int, default=1, help="Adjacent pages when focusing")
    rec.add_argument("--skip-existing", action="store_true")
    rec.add_argument(
        "--no-ocr-json",
        action="store_true",
        help="Skip writing ocr/*.json (saves disk; keep page-NNN.txt)",
    )
    rec.set_defaults(func=lambda a: None)

    bat = sub.add_parser("batch-priority", help="Harvest PRIORITY_RECORD_IDS")
    bat.add_argument("--ids", nargs="*")
    bat.add_argument(
        "--supplement",
        action="store_true",
        help="Also harvest SUPPLEMENT_RECORD_IDS (1344 memoir, WWI, Varne)",
    )
    bat.add_argument("--focus", help="Same as record --focus")
    bat.add_argument("--default-focus", action="store_true")
    bat.add_argument("--focus-if-pages-gt", type=int, default=80)
    bat.add_argument("--focus-context", type=int, default=1)
    bat.add_argument("--skip-existing", action="store_true")
    bat.add_argument("--no-ocr-json", action="store_true")
    bat.add_argument(
        "--other-hits",
        action="store_true",
        help="Also harvest OTHER_HIT_RECORD_IDS (ten secondary اشتمپ index rows)",
    )
    bat.set_defaults(func=lambda a: None)

    ver = sub.add_parser("verify-images", help="Check harvested images under runner/out/")
    ver.add_argument("-o", "--output", help="Harvest root (default runner/out)")
    ver.set_defaults(func=lambda a: None)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.cmd == "token-fleet":
        run_token_fleet(args)
        return
    if args.cmd == "login":
        run_login(args)
        return
    if args.cmd == "token-mint":
        run_token_mint(args)
        return
    if args.cmd == "verify-images":
        run_verify_images(args)
        return

    client = IrdcClient.auto(fleet_url=args.fleet_url, prefer_fleet=args.via_fleet)
    try:
        if args.cmd == "check":
            run_check(client, args)
        elif args.cmd == "search":
            run_search(client, args)
        elif args.cmd == "record":
            run_record(client, args)
        elif args.cmd == "batch-priority":
            run_batch_priority(client, args)
        else:
            parser.error("unknown command")
    finally:
        client.close()


if __name__ == "__main__":
    main()
"""Download large PDFs through a fleet browser session (chunked read)."""
from __future__ import annotations

import base64
import sys
import time


def fetch_pdf_bytes(
    browser,
    pdf_url: str,
    *,
    deadline_sec: float = 900,
    chunk_bytes: int = 1_500_000,
) -> bytes:
    """Fetch in the page background, then read bytes in slices (avoids 30s evaluate cap)."""
    esc = pdf_url.replace("\\", "\\\\").replace("'", "%27")
    js_start = f"""() => {{
  window.__pdf = {{ state: 'loading' }};
  fetch('{esc}', {{ credentials: 'include' }}).then(async r => {{
    if (!r.ok) {{ window.__pdf = {{ state: 'HTTP:' + r.status }}; return; }}
    window.__pdf = {{ state: 'done', bytes: new Uint8Array(await r.arrayBuffer()) }};
  }}).catch(e => {{ window.__pdf = {{ state: 'error:' + e.message }}; }});
  return 'started';
}}"""
    browser.evaluate(js_start)
    deadline = time.monotonic() + deadline_sec
    while (state := browser.evaluate("() => window.__pdf.state")) == "loading":
        if time.monotonic() > deadline:
            sys.exit("PDF fetch did not finish in time — stop and report.")
        time.sleep(5)
    if state != "done":
        sys.exit(f"Refused: fetch {state} for PDF — stop and report.")
    size = int(browser.evaluate("() => window.__pdf.bytes.length"))
    parts: list[bytes] = []
    for start in range(0, size, chunk_bytes):
        b64 = browser.evaluate(
            f"""() => {{
  const b = window.__pdf.bytes.subarray({start}, {start + chunk_bytes});
  let s = '';
  for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192));
  return btoa(s);
}}"""
        )
        parts.append(base64.b64decode(b64))
    data = b"".join(parts)
    if len(data) != size:
        sys.exit(f"Incomplete PDF: {len(data)} of {size} bytes.")
    return data
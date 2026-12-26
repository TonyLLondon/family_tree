"""
Shared browser-fleet helpers for FamilySearch session harvest.

The CLI Bearer value is the fssessionid cookie. In a fleet tab, the platform API
returns 401 on fetch(..., { credentials: 'include' }) alone; verification must
send Authorization: Bearer <fssessionid>.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

REPO_ROOT = Path(__file__).resolve().parents[1]
MCP = ("mcpbundles", "local", "call", "browser-fleet")

LOGIN_URL = "https://www.familysearch.org/auth/familysearch/login?lang=en"
LOGOUT_URL = "https://www.familysearch.org/en/auth/logout"
PORTAL_URL = "https://www.familysearch.org/en/home/portal/"
CURRENT_USER_URL = "https://www.familysearch.org/platform/users/current"
LEASE_FILE = Path("/tmp/fs-lease.txt")

COOKIE_JS = """() => {
  const p = document.cookie.split(';').map(s => s.trim())
    .find(s => s.startsWith('fssessionid='));
  return p ? p.slice('fssessionid='.length) : '';
}"""

# Reads fssessionid from cookie, calls /platform/users/current with Bearer header.
AUTH_WITH_BEARER_JS = """async () => {
  const p = document.cookie.split(';').map(s => s.trim())
    .find(s => s.startsWith('fssessionid='));
  const token = p ? p.slice('fssessionid='.length) : '';
  if (!token) return { status: 0, name: null, tokenLen: 0 };
  const r = await fetch(
    'https://www.familysearch.org/platform/users/current',
    {
      credentials: 'include',
      headers: {
        Authorization: 'Bearer ' + token,
        Accept: 'application/json',
      },
    }
  );
  let name = null;
  if (r.status === 200) {
    const j = await r.json();
    const u = j.users && j.users[0];
    name = u && (u.contactName || u.displayName);
  }
  return { status: r.status, name, tokenLen: token.length };
}"""

OTP_DETECT_JS = """() => !!document.querySelector(
  'input[type=tel], input[name*=code], input[autocomplete=one-time-code]'
)"""


def fleet_call(tool: str, payload: dict) -> dict:
    proc = subprocess.run(
        [*MCP, tool, json.dumps(payload)],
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
        code = inner["error"].get("code") if isinstance(inner["error"], dict) else None
        msg = inner["error"].get("message") if isinstance(inner["error"], dict) else inner["error"]
        raise RuntimeError(f"{tool}: {code or 'error'} — {msg}")
    return inner


def fleet_doctor_ok() -> None:
    doc = fleet_call("fleet_doctor", {})
    if doc.get("ok") is False:
        raise RuntimeError("fleet_doctor failed")
    server = doc.get("server") or {}
    if server and not server.get("reachable"):
        raise RuntimeError("fleet server not reachable")


def fleet_acquire(
    owner: str,
    *,
    profile: str = "familysearch",
    new_window: bool = False,
) -> str:
    acq = fleet_call(
        "fleet_acquire",
        {"owner": owner, "profile": profile, "new_window": new_window},
    )
    lease = str(acq.get("lease_token") or "").strip()
    if not lease:
        raise RuntimeError("fleet_acquire returned no lease_token")
    return lease


def fleet_release(lease: str) -> None:
    if lease.strip():
        try:
            fleet_call("fleet_release", {"lease_token": lease.strip()})
        except RuntimeError:
            pass


def fleet_navigate(lease: str, url: str, *, timeout_ms: int = 90_000) -> None:
    fleet_call(
        "fleet_navigate",
        {
            "lease_token": lease,
            "url": url,
            "wait_until": "load",
            "timeout_ms": timeout_ms,
        },
    )


def fleet_evaluate(lease: str, function: str):
    return fleet_call("fleet_evaluate", {"lease_token": lease, "function": function}).get("value")


def read_cookie_token(lease: str) -> str:
    return (fleet_evaluate(lease, COOKIE_JS) or "").strip()


def auth_state_in_tab(lease: str) -> dict:
    return fleet_evaluate(lease, AUTH_WITH_BEARER_JS) or {}


def verify_token_http(token: str) -> tuple[bool, str | None]:
    """Python-side check (same headers as fs_search.py check)."""
    token = token.strip()
    if not token:
        return False, None
    req = Request(
        CURRENT_USER_URL,
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
            "Accept-Language": "en",
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/146.0.0.0 Safari/537.36"
            ),
        },
    )
    try:
        with urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
    except HTTPError:
        return False, None
    users = data.get("users") or []
    if not users:
        return True, None
    u = users[0]
    return True, u.get("contactName") or u.get("displayName")


def load_dotenv() -> None:
    env_path = REPO_ROOT / ".env"
    if not env_path.is_file():
        print(f"ERROR: missing {env_path} (copy .env.example)", file=sys.stderr)
        sys.exit(1)
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def login_form_js(username: str, password: str) -> str:
    return f"""() => {{
      function setVal(el, value) {{
        if (!el) return false;
        const desc = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'value');
        if (desc && desc.set) desc.set.call(el, value);
        el.dispatchEvent(new Event('input', {{ bubbles: true }}));
        el.dispatchEvent(new Event('change', {{ bubbles: true }}));
        return true;
      }}
      const u = document.querySelector('input[name=username]')
        || document.querySelector('input[type=email]')
        || document.querySelector('input[type=text]');
      const p = document.querySelector('input[type=password]');
      const okU = setVal(u, {json.dumps(username)});
      const okP = setVal(p, {json.dumps(password)});
      const btn = [...document.querySelectorAll('button')].find(b =>
        /sign in|log in|continue/i.test((b.innerText || ''))
      );
      if (btn) btn.click();
      else document.querySelector('form')?.requestSubmit();
      return {{ okU, okP, clicked: !!btn, href: location.href }};
    }}"""


def wait_for_bearer_auth(
    lease: str,
    *,
    timeout_sec: float = 90,
    poll_sec: float = 2,
) -> dict:
    deadline = time.monotonic() + timeout_sec
    last: dict = {}
    while time.monotonic() < deadline:
        if fleet_evaluate(lease, OTP_DETECT_JS):
            raise RuntimeError(
                "FamilySearch is showing a verification / 2FA screen in headed Chrome. "
                "Complete it manually, then run fs_session_env.sh --check"
            )
        last = auth_state_in_tab(lease)
        if last.get("status") == 200 and (last.get("tokenLen") or 0) > 0:
            return last
        time.sleep(poll_sec)
    return last


def harvest_from_profile(
    lease: str,
    *,
    navigate_portal: bool = True,
) -> tuple[str, dict]:
    """Return (fssessionid, auth_state dict) after Bearer-verified session."""
    if navigate_portal:
        fleet_navigate(lease, PORTAL_URL, timeout_ms=60_000)
        time.sleep(1)
    auth = auth_state_in_tab(lease)
    if auth.get("status") != 200:
        token_probe = read_cookie_token(lease)
        hint = ""
        if token_probe:
            hint = " (cookie present — try logout + fs_session_harvest.py)"
        raise RuntimeError(
            f"not authenticated (platform/users/current → {auth.get('status')}){hint}"
        )
    token = read_cookie_token(lease)
    if not token:
        raise RuntimeError("no fssessionid cookie on tab")
    ok, name = verify_token_http(token)
    if not ok:
        raise RuntimeError("tab Bearer check passed but HTTP verify failed")
    if name and not auth.get("name"):
        auth["name"] = name
    return token, auth


def login_via_fleet(
    lease: str,
    username: str,
    password: str,
    *,
    logout_first: bool = True,
) -> tuple[str, dict]:
    if logout_first:
        fleet_navigate(lease, LOGOUT_URL, timeout_ms=60_000)
        time.sleep(2)
    fleet_navigate(lease, LOGIN_URL)
    time.sleep(1)
    filled = fleet_evaluate(lease, login_form_js(username, password)) or {}
    if not filled.get("okU") or not filled.get("okP"):
        raise RuntimeError(f"login form not filled: {filled}")
    auth = wait_for_bearer_auth(lease)
    if auth.get("status") != 200:
        href = fleet_evaluate(lease, "() => location.href")
        raise RuntimeError(
            f"login did not complete (API → {auth.get('status')}, url={href})"
        )
    fleet_navigate(lease, PORTAL_URL, timeout_ms=60_000)
    time.sleep(1)
    return harvest_from_profile(lease, navigate_portal=False)
"""FamilySearch session harvest (fssessionid Bearer). Policy: policies/familysearch-session-harvest.md"""
from __future__ import annotations

import json
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from shared.browser_fleet import (  # noqa: E402
    OTP_DETECT_JS,
    fleet_acquire,
    fleet_doctor_ok,
    fleet_evaluate,
    fleet_navigate,
    fleet_release,
    load_dotenv,
    login_form_js,
)

LOGIN_URL = "https://www.familysearch.org/auth/familysearch/login?lang=en"
LOGOUT_URL = "https://www.familysearch.org/en/auth/logout"
PORTAL_URL = "https://www.familysearch.org/en/home/portal/"
CURRENT_USER_URL = "https://www.familysearch.org/platform/users/current"
LEASE_FILE = Path("/tmp/fs-lease.txt")
PROFILE = "familysearch"

COOKIE_JS = """() => {
  const p = document.cookie.split(';').map(s => s.trim())
    .find(s => s.startsWith('fssessionid='));
  return p ? p.slice('fssessionid='.length) : '';
}"""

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


def read_cookie_token(lease: str) -> str:
    return (fleet_evaluate(lease, COOKIE_JS) or "").strip()


def auth_state_in_tab(lease: str) -> dict:
    return fleet_evaluate(lease, AUTH_WITH_BEARER_JS) or {}


def verify_token_http(token: str) -> tuple[bool, str | None]:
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
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36"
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
"""
Browser-fleet helpers for British Library catalogue (Primo NDE) session harvest.

The CLI Bearer value is the Primo JWT sent as ``Authorization: Bearer …`` on
``/primaws/rest/pub/*`` requests (same token visible in DevTools on catalogue.bl.uk).
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

from shared.browser_fleet import (  # noqa: E402
    OTP_DETECT_JS,
    fleet_acquire,
    fleet_doctor_ok,
    fleet_evaluate,
    fleet_navigate,
    fleet_release,
    load_dotenv,
)

CATALOGUE_HOME = (
    "https://catalogue.bl.uk/nde/home?vid=44BL_MAIN:BLL01_NDE&lang=en"
)
BL_VID = "44BL_MAIN:BLL01_NDE"
BL_INST = "44BL_MAIN"
PRIMO_PNX_SAMPLE = (
    "https://catalogue.bl.uk/primaws/rest/pub/pnxs"
    "?inst=44BL_MAIN&vid=44BL_MAIN%3ABLL01_NDE&lang=en&limit=1&offset=0"
    "&scope=MyInst_and_CI&q=any%2Ccontains%2Ctest"
    "&tab=Everything&skipDelivery=Y"
)
LEASE_FILE = Path("/tmp/bl-lease.txt")
BL_PROFILE = "bl-catalogue"

OPEN_LOGIN_JS = """() => {
  const userBtn = [...document.querySelectorAll('button')].find(b =>
    /user actions menu/i.test(b.getAttribute('aria-label') || b.innerText || '')
  );
  if (userBtn) userBtn.click();
  return { step: 'user_menu', href: location.href };
}"""

CLICK_LOG_IN_JS = """() => {
  const item = [...document.querySelectorAll('[role=menuitem]')].find(el =>
    /log in/i.test((el.innerText || el.textContent || '').trim())
  );
  if (item) item.click();
  return { step: 'log_in', found: !!item };
}"""

CLICK_REGISTERED_READERS_JS = """() => {
  const btn = [...document.querySelectorAll('button')].find(b =>
    /Registered Readers/i.test(b.innerText || b.textContent || '')
  );
  if (btn) btn.click();
  return { clicked: !!btn, href: location.href };
}"""

B2C_EMAIL_JS = """(email) => {
  function setVal(el, value) {
    if (!el) return false;
    const desc = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'value');
    if (desc && desc.set) desc.set.call(el, value);
    else el.value = value;
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
    return true;
  }
  const u = document.querySelector('input[name=username]')
    || document.querySelector('input[type=email]')
    || document.querySelector('#signInName');
  const ok = setVal(u, email);
  const next = [...document.querySelectorAll('button')].find(b =>
    /^\\s*(next|continue|sign in)\\s*$/i.test((b.innerText || '').trim())
  );
  if (next) next.click();
  else document.querySelector('form')?.requestSubmit();
  return { okU: ok, href: location.href };
}"""

B2C_PASSWORD_JS = """(password) => {
  function setVal(el, value) {
    if (!el) return false;
    const desc = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'value');
    if (desc && desc.set) desc.set.call(el, value);
    else el.value = value;
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
    return true;
  }
  const p = document.querySelector('input[type=password]')
    || document.querySelector('input[name=password]');
  const ok = setVal(p, password);
  const btn = [...document.querySelectorAll('button')].find(b =>
    /sign in|log in|continue/i.test((b.innerText || '').trim())
  );
  if (btn) btn.click();
  else document.querySelector('form')?.requestSubmit();
  return { okP: ok, href: location.href };
}"""

FIND_JWT_IN_STORAGE_JS = """() => {
  const hits = [];
  function scan(store, label) {
    for (let i = 0; i < store.length; i++) {
      const key = store.key(i);
      const val = store.getItem(key) || '';
      for (const m of val.matchAll(/eyJ[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+/g)) {
        hits.push({ where: label, key, len: m[0].length, token: m[0] });
      }
    }
  }
  scan(localStorage, 'localStorage');
  scan(sessionStorage, 'sessionStorage');
  hits.sort((a, b) => b.len - a.len);
  return hits;
}"""

FETCH_PRIMO_WITH_INTERCEPT_JS = f"""async () => {{
  const origFetch = window.fetch.bind(window);
  let captured = '';
  window.fetch = async (...args) => {{
    const r = await origFetch(...args);
    try {{
      const init = args[1] || {{}};
      const hdrs = init.headers;
      if (hdrs) {{
        const auth = typeof hdrs.get === 'function' ? hdrs.get('Authorization') : hdrs.Authorization;
        if (auth && auth.startsWith('Bearer eyJ')) captured = auth.slice(7);
      }}
    }} catch (e) {{}}
    return r;
  }};
  const input = document.querySelector('#main-search-bar, input[placeholder*=Search], input[type=search]');
  if (input) {{
    input.focus();
    const desc = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(input), 'value');
    if (desc && desc.set) desc.set.call(input, 'wright persians');
    else input.value = 'wright persians';
    input.dispatchEvent(new Event('input', {{ bubbles: true }}));
  }}
  const submit = [...document.querySelectorAll('button')].find(b =>
    /submit search|search everything/i.test((b.getAttribute('aria-label') || b.innerText || ''))
  );
  if (submit) submit.click();
  await new Promise(r => setTimeout(r, 1500));
  window.fetch = origFetch;
  return {{ captured, capturedLen: captured.length, href: location.href }};
}}"""


def _b2c_email_submit_js(email: str) -> str:
    """Fill email and click Next; return immediately (Next may navigate)."""
    return f"""() => {{
  function setVal(el, value) {{
    if (!el) return false;
    const desc = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'value');
    if (desc && desc.set) desc.set.call(el, value);
    else el.value = value;
    el.dispatchEvent(new Event('input', {{ bubbles: true }}));
    el.dispatchEvent(new Event('change', {{ bubbles: true }}));
    return true;
  }}
  const u = document.querySelector('input[name=username]')
    || document.querySelector('input[type=email]')
    || document.querySelector('#signInName')
    || document.querySelector('input[name=loginfmt]');
  if (!u) return {{ stage: 'no_username', href: location.href }};
  const ok = setVal(u, {json.dumps(email)});
  const btn = [...document.querySelectorAll('button')].find((b) =>
    /^(next|sign in|continue)$/i.test((b.innerText || b.textContent || '').trim())
  );
  if (btn) btn.click();
  else document.querySelector('form')?.requestSubmit();
  return {{ stage: 'email_submitted', okU: ok, clicked: !!btn, href: location.href }};
}}"""


def _b2c_password_submit_js(password: str) -> str:
    """Fill password and click Sign in; return immediately (submit navigates)."""
    return f"""() => {{
  function setVal(el, value) {{
    if (!el) return false;
    const desc = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'value');
    if (desc && desc.set) desc.set.call(el, value);
    else el.value = value;
    el.dispatchEvent(new Event('input', {{ bubbles: true }}));
    el.dispatchEvent(new Event('change', {{ bubbles: true }}));
    return true;
  }}
  const p = document.querySelector('input[type=password]')
    || document.querySelector('input[name=password]')
    || document.querySelector('#password');
  if (!p) return {{ stage: 'no_password', href: location.href }};
  const ok = setVal(p, {json.dumps(password)});
  const btn = [...document.querySelectorAll('button')].find((b) =>
    /sign in|log in|continue|next/i.test((b.innerText || b.textContent || '').trim())
  );
  if (btn) btn.click();
  else document.querySelector('form')?.requestSubmit();
  return {{ stage: 'submitted', okP: ok, clicked: !!btn, href: location.href }};
}}"""


def wait_for_selector(lease: str, js_predicate: str, *, timeout_s: float = 20.0) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            if fleet_evaluate(lease, js_predicate):
                return True
        except RuntimeError as exc:
            if not _nav_interrupted(exc):
                raise
        time.sleep(0.35)
    return False


def _open_user_menu_js() -> str:
    return """() => {
      const userBtn = [...document.querySelectorAll('button')].find((b) =>
        /user actions menu/i.test(b.getAttribute('aria-label') || b.innerText || '')
      );
      if (!userBtn) return { ok: false, step: 'no_user_menu' };
      if (userBtn.getAttribute('aria-expanded') !== 'true') userBtn.click();
      return { ok: true, step: 'user_menu' };
    }"""


def _click_login_menuitem_js() -> str:
    return """() => {
      const logIn = [...document.querySelectorAll('[role=menuitem]')].find((el) =>
        /log in/i.test((el.innerText || el.textContent || '').trim())
      );
      if (logIn) logIn.click();
      return { ok: !!logIn, step: 'log_in' };
    }"""


def _click_registered_readers_js() -> str:
    return """() => {
      const readers = [...document.querySelectorAll('button')].find((b) =>
        /Registered Readers/i.test(b.innerText || b.textContent || '')
      );
      if (readers) readers.click();
      return { ok: !!readers, step: 'registered_readers', href: location.href };
    }"""


def open_reader_login(lease: str) -> None:
    """Open Azure login from catalogue home using short evaluate steps."""
    wait_for_selector(
        lease,
        """() => [...document.querySelectorAll('button')].some((b) =>
          /user actions menu/i.test(b.getAttribute('aria-label') || b.innerText || ''))""",
        timeout_s=15.0,
    )
    opened = fleet_evaluate_resilient(lease, _open_user_menu_js())
    if not (isinstance(opened, dict) and opened.get("ok")):
        raise RuntimeError("Could not open BL user actions menu")
    if not wait_for_selector(
        lease,
        """() => [...document.querySelectorAll('[role=menuitem]')].some((el) =>
          /log in/i.test((el.innerText || el.textContent || '').trim()))""",
        timeout_s=8.0,
    ):
        raise RuntimeError("BL Log in menu item did not appear")
    fleet_evaluate_resilient(lease, _click_login_menuitem_js())
    if not wait_for_selector(
        lease,
        """() => [...document.querySelectorAll('button')].some((b) =>
          /Registered Readers/i.test(b.innerText || b.textContent || ''))""",
        timeout_s=8.0,
    ):
        raise RuntimeError("BL Registered Readers button did not appear")
    try:
        fleet_evaluate(lease, _click_registered_readers_js())
    except RuntimeError as exc:
        if not _nav_interrupted(exc):
            raise


def _b2c_email_js(email: str) -> str:
    body = B2C_EMAIL_JS.split("(email) =>", 1)[1]
    return f"({json.dumps(email)}) => {body}"


def _b2c_password_js(password: str) -> str:
    body = B2C_PASSWORD_JS.split("(password) =>", 1)[1]
    return f"({json.dumps(password)}) => {body}"


def decode_jwt_display_name(token: str) -> str | None:
    try:
        import base64

        payload = token.split(".")[1]
        pad = "=" * (-len(payload) % 4)
        data = json.loads(base64.urlsafe_b64decode(payload + pad))
        return data.get("displayName") or data.get("userName")
    except (ValueError, json.JSONDecodeError, IndexError):
        return None


def verify_bl_token_http(token: str) -> tuple[bool, str | None]:
    token = token.strip()
    if not token:
        return False, None
    referer = f"https://catalogue.bl.uk/nde/search?vid={quote(BL_VID, safe=':')}&lang=en"
    req = Request(
        PRIMO_PNX_SAMPLE,
        headers={
            "Accept": "application/json, text/plain, */*",
            "Authorization": f"Bearer {token}",
            "Referer": referer,
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
        },
    )
    try:
        with urlopen(req, timeout=45) as resp:
            if resp.status != 200:
                return False, None
            json.loads(resp.read().decode())
    except HTTPError:
        return False, None
    except (json.JSONDecodeError, OSError, ValueError):
        return False, None
    name = decode_jwt_display_name(token)
    return True, name


def extract_token_from_storage(lease: str) -> str:
    hits = fleet_evaluate(lease, FIND_JWT_IN_STORAGE_JS) or []
    if not hits:
        return ""
    ranked: list[tuple[int, str]] = []
    for hit in hits:
        tok = (hit.get("token") or "").strip()
        if not tok:
            continue
        name = decode_jwt_display_name(tok) or ""
        # Prefer a signed-in reader JWT over a leftover guest token.
        score = 0 if "anonymous" in name.lower() else 1
        ranked.append((score, tok))
    if not ranked:
        return ""
    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked[0][1]


def extract_token_via_search(lease: str) -> str:
    result = fleet_evaluate(lease, FETCH_PRIMO_WITH_INTERCEPT_JS)
    if isinstance(result, dict):
        tok = (result.get("captured") or "").strip()
        if tok and verify_bl_token_http(tok)[0]:
            return tok
    return extract_token_from_storage(lease)


def _nav_interrupted(exc: BaseException) -> bool:
    msg = str(exc).lower()
    return "navigated or closed" in msg or "inspected target" in msg


def fleet_evaluate_resilient(lease: str, function: str, *, retries: int = 8):
    """Retry evaluate when a click navigates the inspected tab."""
    last: BaseException | None = None
    for _ in range(retries):
        try:
            return fleet_evaluate(lease, function)
        except RuntimeError as exc:
            last = exc
            if not _nav_interrupted(exc):
                raise
            time.sleep(0.4)
    if last:
        raise last
    raise RuntimeError("fleet_evaluate_resilient failed")


def wait_for_href(lease: str, needle: str, *, timeout_s: float = 25.0) -> str:
    """Poll location.href after a click that leaves the current document."""
    deadline = time.time() + timeout_s
    last = ""
    while time.time() < deadline:
        try:
            last = str(fleet_evaluate(lease, "() => location.href") or "")
            if needle in last:
                return last
        except RuntimeError as exc:
            if not _nav_interrupted(exc):
                raise
        time.sleep(0.35)
    raise RuntimeError(f"timed out waiting for URL containing {needle!r} (last={last!r})")


def decode_jwt_payload(token: str) -> dict:
    try:
        import base64

        payload = token.split(".")[1]
        pad = "=" * (-len(payload) % 4)
        data = json.loads(base64.urlsafe_b64decode(payload + pad))
        return data if isinstance(data, dict) else {}
    except (ValueError, json.JSONDecodeError, IndexError):
        return {}


def jwt_is_reader(token: str, name: str | None = None) -> bool:
    if not token:
        return False
    data = decode_jwt_payload(token)
    group = str(data.get("userGroup") or "").strip().lower()
    if group == "guest":
        return False
    if group == "reader":
        return True
    label = (name or data.get("displayName") or data.get("userName") or "").strip().lower()
    return bool(label) and "anonymous" not in label


def harvest_bl_token(lease: str) -> tuple[str, dict]:
    """Return (jwt, info dict with name) from an already signed-in bl-catalogue tab."""
    fleet_navigate(lease, CATALOGUE_HOME, timeout_ms=45_000)
    time.sleep(0.5)
    token = ""
    deadline = time.time() + 8.0
    while time.time() < deadline:
        token = extract_token_from_storage(lease)
        if token:
            break
        time.sleep(0.4)
    if not token:
        token = extract_token_via_search(lease)
    if not token:
        raise RuntimeError("no Primo JWT in catalogue tab")
    ok, name = verify_bl_token_http(token)
    if not ok:
        raise RuntimeError("JWT found but primaws sample request failed (expired?)")
    info = {"name": name or decode_jwt_display_name(token)}
    return token, info


def logout_via_fleet(lease: str) -> None:
    """Sign the catalogue profile out so the next login starts from a guest session."""
    fleet_navigate(lease, CATALOGUE_HOME, timeout_ms=45_000)
    wait_for_selector(
        lease,
        """() => [...document.querySelectorAll('button')].some((b) =>
          /user actions menu/i.test(b.getAttribute('aria-label') || b.innerText || ''))""",
        timeout_s=15.0,
    )
    if not _catalogue_ui_logged_in(lease):
        try:
            fleet_evaluate(
                lease,
                """() => {
                  try { sessionStorage.removeItem('primoExploreJwt'); } catch (e) {}
                  try { localStorage.removeItem('primoExploreJwt'); } catch (e) {}
                  return true;
                }""",
            )
        except RuntimeError:
            pass
        return
    fleet_evaluate_resilient(lease, _open_user_menu_js())
    if not wait_for_selector(
        lease,
        """() => [...document.querySelectorAll('[role=menuitem]')].some((el) =>
          /log out/i.test((el.innerText || el.textContent || '').trim()))""",
        timeout_s=8.0,
    ):
        raise RuntimeError("BL Log out menu item did not appear")
    try:
        fleet_evaluate(
            lease,
            """() => {
              const item = [...document.querySelectorAll('[role=menuitem]')].find((el) =>
                /log out/i.test((el.innerText || el.textContent || '').trim())
              );
              if (item) item.click();
              return { clicked: !!item };
            }""",
        )
    except RuntimeError as exc:
        if not _nav_interrupted(exc):
            raise
    # SAML logout leaves catalogue.bl.uk; do not navigate away until it returns.
    deadline = time.time() + 25.0
    saw_idp = False
    while time.time() < deadline:
        try:
            href = str(fleet_evaluate(lease, "() => location.href") or "")
        except RuntimeError as exc:
            if not _nav_interrupted(exc):
                raise
            time.sleep(0.35)
            continue
        if "ciamlogin.com" in href or "login.microsoftonline.com" in href:
            saw_idp = True
        if saw_idp and "catalogue.bl.uk" in href:
            break
        if "catalogue.bl.uk" in href and "performLogout" in href:
            break
        time.sleep(0.35)
    fleet_navigate(lease, CATALOGUE_HOME, timeout_ms=45_000)
    if _catalogue_ui_logged_in(lease):
        raise RuntimeError("BL catalogue logout did not finish")
    try:
        fleet_evaluate(
            lease,
            """() => {
              try { sessionStorage.removeItem('primoExploreJwt'); } catch (e) {}
              try { localStorage.removeItem('primoExploreJwt'); } catch (e) {}
              return true;
            }""",
        )
    except RuntimeError:
        pass


def ensure_reader_session(
    lease: str,
    username: str,
    password: str,
    *,
    force_login: bool = False,
) -> tuple[str, dict]:
    """Return a signed-in reader JWT, logging in from .env when the profile is a guest."""
    if force_login:
        logout_via_fleet(lease)
    else:
        try:
            fleet_navigate(lease, CATALOGUE_HOME, timeout_ms=45_000)
            if _catalogue_ui_logged_in(lease):
                token, info = harvest_bl_token(lease)
                if jwt_is_reader(token, info.get("name")):
                    return token, info
        except RuntimeError:
            pass
    if not username or not password:
        raise RuntimeError("BL reader login needs BL_USERNAME and BL_PASSWORD in .env")
    return login_via_fleet(lease, username, password)


def _catalogue_menu_labels(lease: str) -> list[str]:
    wait_for_selector(
        lease,
        """() => [...document.querySelectorAll('button')].some((b) =>
          /user actions menu/i.test(b.getAttribute('aria-label') || b.innerText || ''))""",
        timeout_s=15.0,
    )
    fleet_evaluate_resilient(lease, _open_user_menu_js())
    deadline = time.time() + 6.0
    labels: list[str] = []
    while time.time() < deadline:
        raw = fleet_evaluate_resilient(
            lease,
            """() => [...document.querySelectorAll('[role=menuitem]')].map((el) =>
              (el.innerText || el.textContent || el.getAttribute('aria-label') || '').trim()
            ).filter(Boolean)""",
        )
        if isinstance(raw, list) and raw:
            labels = [str(x) for x in raw]
            break
        time.sleep(0.25)
    return labels


def _catalogue_ui_logged_in(lease: str) -> bool:
    labels = [x.lower() for x in _catalogue_menu_labels(lease)]
    return any(t in ("log out", "logout") or t.endswith("log out") for t in labels)


def _catalogue_logged_in(lease: str) -> bool:
    if _catalogue_ui_logged_in(lease):
        return True
    token = extract_token_from_storage(lease)
    if not token:
        return False
    name = (decode_jwt_display_name(token) or "").lower()
    # Stale reader JWT can linger after UI logout; trust the menu when it is available.
    return False if name and "anonymous" not in name else False


def _azure_page_state(lease: str) -> dict:
    try:
        state = fleet_evaluate_resilient(
            lease,
            """() => ({
              href: location.href,
              pgid: (window.$Config && window.$Config.pgid) || '',
              err: (window.$Config && (window.$Config.strServiceExceptionMessage || window.$Config.sErrorCode)) || ''
            })""",
        )
        return state if isinstance(state, dict) else {}
    except RuntimeError:
        return {}


def _submit_azure_password_js(email: str, password: str) -> str:
    """POST credentials from $Config when Fabric never mounts the login form."""
    return f"""async () => {{
      const email = {json.dumps(email)};
      const password = {json.dumps(password)};
      const c = window.$Config || {{}};
      if (!c.urlPost || !c.sFT || !c.sCtx || !c.canary || !c.urlGetCredentialType) {{
        return {{ ok: false, reason: 'missing_config' }};
      }}
      const cred = await fetch(c.urlGetCredentialType, {{
        method: 'POST',
        headers: {{
          'Content-Type': 'application/json; charset=UTF-8',
          canary: c.apiCanary || c.canary
        }},
        body: JSON.stringify({{
          username: email,
          isOtherIdpSupported: true,
          checkPhones: false,
          isRemoteNGCSupported: true,
          isCookieBannerShown: false,
          isFidoSupported: true,
          originalRequest: c.sCtx,
          country: 'GB',
          forceotclogin: false,
          isExternalFederationDisallowed: false,
          isRemoteConnectSupported: false,
          federationFlags: 0,
          isSignup: false,
          flowToken: c.sFT,
          isAccessPassSupported: true
        }})
      }});
      const j = await cred.json();
      const form = document.createElement('form');
      form.method = 'POST';
      form.action = c.urlPost;
      const fields = {{
        i13: '0',
        login: email,
        loginfmt: email,
        type: '11',
        LoginOptions: '3',
        passwd: password,
        canary: j.apiCanary || c.canary,
        ctx: c.sCtx,
        flowToken: j.FlowToken || c.sFT,
        hpgrequestid: c.sessionId || '',
        ps: '2',
        NewUser: '1',
        fspost: '0',
        i21: '0',
        CookieDisclosure: '0',
        IsFidoSupported: '1',
        isSignupPost: '0'
      }};
      for (const [k, v] of Object.entries(fields)) {{
        const input = document.createElement('input');
        input.type = 'hidden';
        input.name = k;
        input.value = v;
        form.appendChild(input);
      }}
      document.body.appendChild(form);
      form.submit();
      return {{ ok: true, ifExists: j.IfExistsResult }};
    }}"""


def _continue_azure_interrupt(lease: str) -> None:
    fleet_evaluate_resilient(
        lease,
        """() => {
          const form = document.querySelector('form');
          if (!form) return false;
          const cont = form.querySelector('[name=ContinueAuth]');
          if (cont) cont.value = 'true';
          form.submit();
          return true;
        }""",
    )


def _finish_azure_login(lease: str) -> None:
    deadline = time.time() + 40.0
    while time.time() < deadline:
        state = _azure_page_state(lease)
        href = str(state.get("href") or "")
        pgid = str(state.get("pgid") or "")
        err = str(state.get("err") or "")
        if "catalogue.bl.uk" in href:
            if _catalogue_ui_logged_in(lease):
                return
            time.sleep(0.5)
            continue
        if pgid == "ConvergedError" or err.startswith("AADSTS"):
            raise RuntimeError(f"Azure login error ({err or pgid})")
        if pgid in ("CmsiInterrupt", "KmsiInterrupt") or "kmsi" in href or "appverify" in href:
            try:
                _continue_azure_interrupt(lease)
            except RuntimeError as exc:
                if not _nav_interrupted(exc):
                    raise
        time.sleep(0.5)
    raise RuntimeError("timed out waiting for catalogue after Azure login")


def login_via_fleet(
    lease: str,
    username: str,
    password: str,
    *,
    logout_first: bool = False,
) -> tuple[str, dict]:
    fleet_navigate(lease, CATALOGUE_HOME, timeout_ms=45_000)
    wait_for_selector(
        lease,
        """() => [...document.querySelectorAll('button')].some((b) =>
          /user actions menu/i.test(b.getAttribute('aria-label') || b.innerText || ''))""",
        timeout_s=15.0,
    )

    if logout_first:
        logout_via_fleet(lease)
        fleet_navigate(lease, CATALOGUE_HOME, timeout_ms=45_000)
        time.sleep(2.0)
    elif _catalogue_ui_logged_in(lease):
        token, info = harvest_bl_token(lease)
        if jwt_is_reader(token, info.get("name")):
            return token, info

    href = fleet_evaluate_resilient(lease, "() => location.href") or ""
    if "ciamlogin.com" not in href:
        open_reader_login(lease)
        deadline = time.time() + 25.0
        href = ""
        while time.time() < deadline:
            try:
                href = str(fleet_evaluate(lease, "() => location.href") or "")
            except RuntimeError as exc:
                if not _nav_interrupted(exc):
                    raise
                time.sleep(0.35)
                continue
            if "ciamlogin.com" in href:
                break
            if "catalogue.bl.uk" in href and _catalogue_ui_logged_in(lease):
                token, info = harvest_bl_token(lease)
                if jwt_is_reader(token, info.get("name")):
                    return token, info
            time.sleep(0.35)
        else:
            raise RuntimeError(f"timed out waiting for Azure login or reader session (last={href!r})")
        if "ciamlogin.com" not in href:
            raise RuntimeError(f"BL login left catalogue without Azure (url={href})")

    if fleet_evaluate_resilient(lease, OTP_DETECT_JS):
        raise RuntimeError(
            "BL sign-in shows verification / 2FA. Complete manually in headed Chrome, "
            "then run bl_session_env.sh --check"
        )

    form_ready = wait_for_selector(
        lease,
        """() => !!(document.querySelector('input[name=username]')
          || document.querySelector('input[type=email]')
          || document.querySelector('#signInName')
          || document.querySelector('input[name=loginfmt]')
          || document.querySelector('input[type=password]'))""",
        timeout_s=8.0,
    )
    if form_ready:
        try:
            email_step = fleet_evaluate(lease, _b2c_email_submit_js(username))
        except RuntimeError as exc:
            if not _nav_interrupted(exc):
                raise
            email_step = {"stage": "email_submitted"}
        if isinstance(email_step, dict) and email_step.get("stage") == "no_username":
            email_step = {"stage": "email_submitted"}
        if not wait_for_selector(
            lease,
            "() => !!document.querySelector('input[type=password], input[name=password], #password')",
            timeout_s=20.0,
        ):
            href = ""
            try:
                href = str(fleet_evaluate_resilient(lease, "() => location.href") or "")
            except RuntimeError:
                pass
            raise RuntimeError(f"BL Azure password field did not appear (url={href})")
        try:
            b2c = fleet_evaluate(lease, _b2c_password_submit_js(password))
        except RuntimeError as exc:
            if not _nav_interrupted(exc):
                raise
            b2c = {"stage": "submitted", "href": ""}
        if not isinstance(b2c, dict) or b2c.get("stage") not in ("ok", "submitted"):
            stage = b2c.get("stage") if isinstance(b2c, dict) else repr(b2c)
            href = b2c.get("href") if isinstance(b2c, dict) else ""
            raise RuntimeError(f"login did not complete (stage={stage}, url={href})")
    else:
        try:
            posted = fleet_evaluate(lease, _submit_azure_password_js(username, password))
        except RuntimeError as exc:
            if not _nav_interrupted(exc):
                raise
            posted = {"ok": True}
        if isinstance(posted, dict) and posted.get("ok") is False:
            raise RuntimeError(
                f"BL Azure login form did not appear and config POST failed ({posted.get('reason')})"
            )

    _finish_azure_login(lease)
    deadline = time.time() + 15.0
    while time.time() < deadline:
        if _catalogue_ui_logged_in(lease):
            break
        time.sleep(0.4)
    token, info = harvest_bl_token(lease)
    if not jwt_is_reader(token, info.get("name")):
        raise RuntimeError("BL login finished without a reader JWT")
    return token, info
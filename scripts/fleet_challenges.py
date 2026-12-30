"""Cloudflare / CAPTCHA settling for browser-fleet archive scripts.

Uses:
- ``fleet_wait`` + polling for Cloudflare interstitials to clear (headed Chrome).
- ``fleet_solve_captcha`` (CapSolver reCAPTCHA v2) when a site key is on the page.
- Direct CapSolver ``AntiTurnstileTaskProxyLess`` when a Turnstile widget is present.

API key: ``CAPSOLVER_API_KEY`` or ``BROWSER_FLEET_CAPSOLVER_API_KEY`` (same as browser-fleet).
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

from fleet_browser import fleet

_CREATE = "https://api.capsolver.com/createTask"
_RESULT = "https://api.capsolver.com/getTaskResult"

CHALLENGE_MARKERS = (
    "Just a moment",
    "Performing security verification",
    "Verifying your browser",
    "Checking your browser",
    "security service to protect",
)

HARD_BLOCK_MARKERS = (
    "Sorry, you have been blocked",
    "you have been blocked",
    "Access denied",
)

JS_PAGE_STATE = """() => ({
  title: document.title,
  href: location.href,
  snippet: (document.body && document.body.innerText || '').slice(0, 1200),
  turnstileKey: document.querySelector('.cf-turnstile[data-sitekey]')?.getAttribute('data-sitekey') || '',
  recaptchaKey: document.querySelector('.g-recaptcha[data-sitekey]')?.getAttribute('data-sitekey')
    || document.querySelector('[data-sitekey]:not(.cf-turnstile)')?.getAttribute('data-sitekey') || '',
  hasRecaptchaFrame: !!document.querySelector('iframe[src*="recaptcha/api2"]'),
  hasCfTurnstileInput: !!document.querySelector('input[name="cf-turnstile-response"]'),
  hasChallengePlatform: [...document.querySelectorAll('script[src]')]
    .some(s => (s.src || '').includes('cdn-cgi/challenge-platform')),
  turnstileIframe: !!document.querySelector('iframe[src*="challenges.cloudflare.com"]'),
  userAgent: navigator.userAgent,
})"""

JS_CHALLENGE_HTML = """() => document.documentElement.outerHTML.slice(0, 120000)"""

JS_HAS_CLEARANCE = """() => document.cookie.split(';').some(c => c.trim().startsWith('cf_clearance='))"""


def cloudflare_proxy() -> str:
    for name in (
        "CAPSOLVER_CLOUDFLARE_PROXY",
        "BROWSER_FLEET_CLOUDFLARE_PROXY",
        "CLOUDFLARE_SOLVER_PROXY",
    ):
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return ""


def capsolver_key() -> str:
    key = capsolver_key_optional()
    if not key:
        raise SystemExit(
            "CapSolver API key missing (CAPSOLVER_API_KEY). "
            "MCPBundles launcher can inject SSM /mcp-bundle/fma-harvest/capsolver_api_key."
        )
    return key


def capsolver_key_optional() -> str:
    for name in ("CAPSOLVER_API_KEY", "BROWSER_FLEET_CAPSOLVER_API_KEY"):
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return ""


def _capsolver_post(payload: dict) -> dict:
    key = capsolver_key()
    if not key:
        raise SystemExit(
            "CapSolver API key missing (CAPSOLVER_API_KEY). "
            "MCPBundles launcher can inject SSM /mcp-bundle/fma-harvest/capsolver_api_key."
        )
    body = json.dumps({**payload, "clientKey": key}).encode()
    req = urllib.request.Request(
        _CREATE if "task" in payload else _RESULT,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            parsed = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"CapSolver HTTP {exc.code}: {exc.read(200)!r}") from exc
    if parsed.get("errorId"):
        raise SystemExit(
            f"CapSolver error: {parsed.get('errorCode') or parsed.get('errorDescription')}"
        )
    return parsed


def solve_turnstile(website_url: str, website_key: str) -> str:
    created = _capsolver_post(
        {
            "task": {
                "type": "AntiTurnstileTaskProxyLess",
                "websiteURL": website_url,
                "websiteKey": website_key,
            }
        }
    )
    task_id = str(created.get("taskId") or "")
    if not task_id:
        raise SystemExit("CapSolver Turnstile: no taskId")
    for _ in range(45):
        time.sleep(2)
        result = _capsolver_post({"taskId": task_id})
        status = str(result.get("status") or "")
        if status == "processing":
            continue
        if status != "ready":
            raise SystemExit(f"CapSolver Turnstile status: {status or 'empty'}")
        solution = result.get("solution") or {}
        token = str(solution.get("token") or "")
        if not token:
            raise SystemExit("CapSolver Turnstile: empty token")
        return token
    raise SystemExit("CapSolver Turnstile timed out")


JS_INJECT_TURNSTILE = """(token) => {
  const fields = document.querySelectorAll('[name="cf-turnstile-response"], input[name="cf-turnstile-response"]');
  fields.forEach(el => { el.value = token; });
  let invoked = [];
  try {
    if (window.turnstile && typeof window.turnstile.getResponse === 'function') {
      window.turnstile.getResponse = () => token;
    }
  } catch (_e) {}
  return {fields: fields.length, tokenLen: token.length, invoked};
}"""


def inject_turnstile(lease: str, token: str) -> dict:
    return fleet(
        "fleet_evaluate",
        lease_token=lease,
        function=f"() => ({JS_INJECT_TURNSTILE})({json.dumps(token)})",
    ).get("value") or {}


def solve_anticloudflare(
    website_url: str,
    *,
    html: str = "",
    proxy: str = "",
    user_agent: str = "",
) -> dict:
    """CapSolver managed-challenge clearance (cf_clearance). Needs sticky proxy."""
    proxy = proxy.strip() or cloudflare_proxy()
    if not proxy:
        raise SystemExit(
            "AntiCloudflareTask needs a sticky proxy "
            "(CAPSOLVER_CLOUDFLARE_PROXY or BROWSER_FLEET_CLOUDFLARE_PROXY)."
        )
    task: dict = {
        "type": "AntiCloudflareTask",
        "websiteURL": website_url,
        "proxy": proxy,
    }
    if user_agent:
        task["userAgent"] = user_agent
    if html:
        task["html"] = html[:120000]
    created = _capsolver_post({"task": task})
    task_id = str(created.get("taskId") or "")
    if not task_id:
        raise SystemExit("CapSolver AntiCloudflareTask: no taskId")
    for _ in range(45):
        time.sleep(2)
        result = _capsolver_post({"taskId": task_id})
        status = str(result.get("status") or "")
        if status == "processing":
            continue
        if status != "ready":
            raise SystemExit(f"CapSolver AntiCloudflareTask status: {status or 'empty'}")
        solution = result.get("solution") or {}
        if not solution.get("cookies") and not solution.get("token"):
            raise SystemExit("CapSolver AntiCloudflareTask: empty solution")
        return solution
    raise SystemExit("CapSolver AntiCloudflareTask timed out")


def inject_clearance_cookies(lease: str, solution: dict, *, host: str) -> dict:
    """Apply cf_clearance (and friends) from CapSolver to the leased tab."""
    cookies_raw = solution.get("cookies") or {}
    if isinstance(cookies_raw, dict):
        pairs = list(cookies_raw.items())
    else:
        pairs = []
    domain = host if host.startswith(".") else f".{host.lstrip('.')}"
    payload = []
    for name, value in pairs:
        payload.append(
            {
                "name": str(name),
                "value": str(value),
                "domain": domain,
                "path": "/",
                "secure": True,
                "httpOnly": name != "cf_clearance",
                "sameSite": "None" if name == "cf_clearance" else "Lax",
            }
        )
    if not payload:
        token = str(solution.get("token") or "")
        if token:
            payload.append(
                {
                    "name": "cf_clearance",
                    "value": token,
                    "domain": domain,
                    "path": "/",
                    "secure": True,
                    "httpOnly": True,
                    "sameSite": "None",
                }
            )
    if not payload:
        return {"set": 0}
    return fleet("fleet_set_cookies", lease_token=lease, cookies=payload)


def solve_recaptcha_fleet(lease: str, website_url: str = "", website_key: str = "") -> dict:
    payload = {"lease_token": lease}
    if website_url:
        payload["website_url"] = website_url
    if website_key:
        payload["website_key"] = website_key
    return fleet("fleet_solve_captcha", **payload)


def settle_page(
    lease: str,
    *,
    timeout_sec: float = 90,
    solve: bool = True,
    focus: bool = True,
    anticf_host: str = "",
) -> dict:
    """Wait for Cloudflare interstitial; optionally solve Turnstile / reCAPTCHA."""
    deadline = time.time() + timeout_sec
    log: dict = {"actions": []}
    tried_anticf = False
    if focus:
        try:
            fleet("fleet_focus", lease_token=lease)
            log["actions"].append({"focus": True})
        except SystemExit:
            pass
    while time.time() < deadline:
        state = fleet(
            "fleet_evaluate", lease_token=lease, function=JS_PAGE_STATE
        ).get("value") or {}
        snippet = str(state.get("snippet") or "")
        on_challenge = any(m in snippet for m in CHALLENGE_MARKERS)
        if focus and on_challenge:
            try:
                fleet("fleet_focus", lease_token=lease)
            except SystemExit:
                pass
        if any(m in snippet for m in HARD_BLOCK_MARKERS) and "Ray ID" in snippet:
            log["blocked"] = True
            if solve and state.get("turnstileKey"):
                token = solve_turnstile(str(state.get("href") or ""), str(state["turnstileKey"]))
                inj = inject_turnstile(lease, token)
                log["actions"].append({"turnstile": inj})
                fleet("fleet_wait", lease_token=lease, time_sec=3)
                continue
            break
        if on_challenge:
            managed = bool(
                state.get("hasChallengePlatform")
                and state.get("hasCfTurnstileInput")
                and not state.get("turnstileIframe")
                and not state.get("turnstileKey")
            )
            if (
                solve
                and managed
                and not tried_anticf
                and capsolver_key_optional()
                and cloudflare_proxy()
                and anticf_host
            ):
                tried_anticf = True
                href = str(state.get("href") or "")
                html = str(
                    fleet("fleet_evaluate", lease_token=lease, function=JS_CHALLENGE_HTML).get(
                        "value"
                    )
                    or ""
                )
                ua = str(state.get("userAgent") or "")
                try:
                    solution = solve_anticloudflare(href, html=html, user_agent=ua)
                    inj = inject_clearance_cookies(lease, solution, host=anticf_host)
                    log["actions"].append({"anticloudflare": inj})
                    fleet("fleet_navigate", lease_token=lease, url=href, wait_until="load")
                    fleet("fleet_wait", lease_token=lease, time_sec=3)
                except SystemExit as exc:
                    log["actions"].append({"anticloudflare_error": str(exc)[:240]})
                continue
            if solve and state.get("turnstileKey"):
                token = solve_turnstile(str(state.get("href") or ""), str(state["turnstileKey"]))
                inj = inject_turnstile(lease, token)
                log["actions"].append({"turnstile": inj})
                fleet("fleet_wait", lease_token=lease, time_sec=4)
                continue
            fleet("fleet_wait", lease_token=lease, time_sec=2)
            continue
        if solve and state.get("hasRecaptchaFrame") and state.get("recaptchaKey"):
            try:
                res = solve_recaptcha_fleet(
                    lease,
                    str(state.get("href") or ""),
                    str(state["recaptchaKey"]),
                )
                log["actions"].append({"recaptcha": True, "detail": {k: res.get(k) for k in ("ok", "token_len")}})
                fleet("fleet_wait", lease_token=lease, time_sec=3)
                continue
            except SystemExit:
                pass
        log["ok"] = True
        log["title"] = state.get("title")
        log["href"] = state.get("href")
        return log
    log["ok"] = False
    log["timeout_sec"] = timeout_sec
    return log
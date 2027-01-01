"""
Browser-fleet MCP helpers shared across platform session harvests.

See projects/platform_sessions/AGENTS.md
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MCP = ("mcpbundles", "local", "call", "browser-fleet")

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
    # Other projects' attached Chromes sit on reserved ports; that conflict is not ours.
    conflicts = [c for c in doc.get("conflicts") or [] if "reserved port" not in str(c)]
    if doc.get("ok") is False and (conflicts or not doc.get("conflicts")):
        raise RuntimeError(f"fleet_doctor failed: {conflicts}")
    server = doc.get("server") or {}
    if server and not server.get("reachable"):
        raise RuntimeError("fleet server not reachable")


def fleet_acquire(
    owner: str,
    *,
    profile: str,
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


def save_env_var(name: str, value: str) -> None:
    """Set ``name=value`` in the repo ``.env``, keeping every other line."""
    env_path = REPO_ROOT / ".env"
    lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []
    lines = [ln for ln in lines if ln.split("=", 1)[0].strip() != name]
    env_path.touch(mode=0o600, exist_ok=True)
    env_path.chmod(0o600)
    env_path.write_text("\n".join([*lines, f"{name}={value}"]) + "\n", encoding="utf-8")
    os.environ[name] = value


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
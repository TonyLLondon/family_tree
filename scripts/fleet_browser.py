"""Read pages through a browser-fleet Chrome, paced across runs.

For sites whose browser check or JavaScript rules out plain requests.

Only one script may hold a given fleet ``profile`` at a time; concurrent acquires
knock out the other lease (``unknown_lease``). ``Browser`` takes an exclusive
``flock`` on ``~/.cache/family_tree/fleet_locks/<profile>.lock`` until release.
"""
import json
import os
import subprocess
import sys
import time
from contextlib import contextmanager

try:
    import fcntl
except ImportError:  # Windows — vault agents run on macOS; degrade gracefully
    fcntl = None  # type: ignore[assignment]

PAUSE = 5.0
REFUSALS = ("Too Many Requests", "Access denied", "Zugriff verweigert")
FLEET_LOCK_DIR = os.path.expanduser("~/.cache/family_tree/fleet_locks")
LOCK_WAIT_LOG_SEC = 30.0


@contextmanager
def profile_fleet_lock(profile: str, *, owner: str = ""):
    """Block until this profile's fleet slot is free, then hold until exit."""
    os.makedirs(FLEET_LOCK_DIR, exist_ok=True)
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in profile) or "default"
    path = os.path.join(FLEET_LOCK_DIR, f"{safe}.lock")
    with open(path, "a+", encoding="utf-8") as handle:
        handle.write(f"waiting pid={os.getpid()} owner={owner!r}\n")
        handle.flush()
        if fcntl is not None:
            started = time.time()
            while True:
                try:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    elapsed = time.time() - started
                    if elapsed >= LOCK_WAIT_LOG_SEC and int(elapsed) % int(LOCK_WAIT_LOG_SEC) < 1:
                        print(
                            f"Waiting for browser-fleet profile {profile!r} "
                            f"({int(elapsed)}s; lock {path})…",
                            file=sys.stderr,
                            flush=True,
                        )
                    time.sleep(0.5)
        handle.seek(0)
        handle.truncate()
        handle.write(f"held pid={os.getpid()} owner={owner!r}\n")
        handle.flush()
        try:
            yield
        finally:
            if fcntl is not None:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def fleet(tool, **args):
    run = subprocess.run(
        ["mcpbundles", "local", "call", "browser-fleet", tool, json.dumps(args)],
        capture_output=True, text=True, timeout=180,
    )
    if run.returncode:
        raise SystemExit(f"{tool} failed: {(run.stderr or run.stdout).strip()[-600:]}")
    out = run.stdout
    result = json.loads(json.loads(out)["content_text"])
    if not result.get("ok"):
        raise SystemExit(f"{tool} failed: {result}")
    return result


BF_VENV_PYTHON = os.path.expanduser(
    "~/Documents/Projects/mcp_bundles/internal_github_repos/browser-fleet/.venv/bin/python"
)


class Browser:
    def __init__(self, site, profile="family-tree", *, acquire_extra: dict | None = None):
        self.site, self.profile = site, profile
        self.stamp = os.path.expanduser(f"~/.cache/family_tree/{site}_last_request")
        self._profile_lock = None
        self._acquire_extra = dict(acquire_extra or {})
        self.debug_port: int | None = None
        self.target_id: str = ""

    def __enter__(self):
        self._profile_lock = profile_fleet_lock(self.profile, owner=self.site)
        self._profile_lock.__enter__()
        acq = fleet("fleet_acquire", owner=self.site, profile=self.profile, **self._acquire_extra)
        self.lease = acq["lease_token"]
        self.debug_port = acq.get("debug_port")
        self.target_id = str(acq.get("target_id") or "")
        return self

    def __exit__(self, *_):
        try:
            fleet("fleet_release", lease_token=self.lease)
        finally:
            if self._profile_lock is not None:
                self._profile_lock.__exit__(None, None, None)
                self._profile_lock = None

    def fresh_tab_reacquire(self) -> None:
        """Release the lease and acquire a new window on the same profile."""
        fleet("fleet_release", lease_token=self.lease)
        time.sleep(2)
        acq = fleet(
            "fleet_acquire",
            owner=self.site,
            profile=self.profile,
            new_window=True,
            **self._acquire_extra,
        )
        self.lease = acq["lease_token"]
        self.debug_port = acq.get("debug_port")
        self.target_id = str(acq.get("target_id") or "")

    def evaluate(self, function):
        result = fleet("fleet_evaluate", lease_token=self.lease, function=function)
        if result.get("ok") is False and result.get("exception"):
            raise SystemExit(f"evaluate failed: {result['exception'].get('text', result)}")
        return result.get("value")

    def wait(self, seconds: float) -> None:
        fleet("fleet_wait", lease_token=self.lease, time_sec=seconds)

    def focus(self) -> None:
        """Bring the leased Chrome window to the front (helps some CF interstitials)."""
        try:
            fleet("fleet_focus", lease_token=self.lease)
        except SystemExit:
            pass

    def set_cookies(self, cookies: list[dict]) -> dict:
        return fleet("fleet_set_cookies", lease_token=self.lease, cookies=cookies)

    def add_init_script(self, source: str) -> dict:
        """Register JS to run before each new document (CDP Page.addScriptToEvaluateOnNewDocument)."""
        try:
            return fleet("fleet_add_init_script", lease_token=self.lease, source=source)
        except SystemExit:
            if not self.debug_port or not self.target_id:
                raise
            helper = os.path.join(os.path.dirname(__file__), "cdp_page_init.py")
            py = BF_VENV_PYTHON if os.path.isfile(BF_VENV_PYTHON) else sys.executable
            run = subprocess.run(
                [py, helper, str(int(self.debug_port)), self.target_id],
                input=source,
                capture_output=True,
                text=True,
                timeout=60,
            )
            if run.returncode:
                raise SystemExit(
                    f"add_init_script failed (fleet + CDP fallback): {(run.stderr or run.stdout)[-400:]}"
                )
            return json.loads((run.stdout or "{}").strip() or "{}")

    def resize(self, width: int, height: int) -> None:
        fleet(
            "fleet_resize",
            lease_token=self.lease,
            width=int(width),
            height=int(height),
        )

    def screenshot(self, path: str) -> str:
        return fleet(
            "fleet_screenshot",
            lease_token=self.lease,
            save_path=os.path.abspath(path),
        )["saved_path"]

    def snapshot(self, *, interactive_only: bool = False, depth: int | None = None) -> dict:
        payload: dict = {"lease_token": self.lease, "interactive_only": interactive_only}
        if depth is not None:
            payload["depth"] = int(depth)
        return fleet("fleet_snapshot", **payload)

    def click_dom(self, label: str) -> dict:
        return fleet("fleet_click_dom", lease_token=self.lease, label=label)

    def type_ref(self, ref: str, element: str, text: str, *, clear: bool = True) -> dict:
        return fleet(
            "fleet_type",
            lease_token=self.lease,
            ref=ref,
            element=element,
            text=text,
            clear=clear,
        )

    def press_key(self, key: str, *, ref: str = "", element: str = "") -> dict:
        payload: dict = {"lease_token": self.lease, "key": key}
        if ref:
            payload["ref"] = ref
        if element:
            payload["element"] = element
        return fleet("fleet_press_key", **payload)

    def pace(self):
        try:
            wait = PAUSE - (time.time() - os.path.getmtime(self.stamp))
        except OSError:
            wait = 0
        if wait > 0:
            time.sleep(wait)
        os.makedirs(os.path.dirname(self.stamp), exist_ok=True)
        open(self.stamp, "w").close()

    def navigate(
        self,
        url: str,
        *,
        settle: bool = True,
        wait_until: str = "load",
        settle_timeout_sec: float = 90,
        anticf_host: str = "",
        raise_on_settle_fail: bool = True,
    ) -> None:
        """Open ``url``; optionally wait out Cloudflare and solve CAPTCHAs."""
        self.pace()
        fleet(
            "fleet_navigate",
            lease_token=self.lease,
            url=url,
            wait_until=wait_until,
        )
        if settle:
            from fleet_challenges import settle_page

            outcome = settle_page(
                self.lease,
                timeout_sec=settle_timeout_sec,
                anticf_host=anticf_host.strip(),
            )
            if not outcome.get("ok") and raise_on_settle_fail:
                snippet = self.evaluate(
                    "() => document.title + ' | ' + (document.body.innerText||'').slice(0, 280)"
                )
                if any(x in snippet for x in ("blocked", "Just a moment", "Verifying")):
                    raise SystemExit(
                        f"Page challenge not cleared after settle: {snippet}\n{outcome}"
                    )

    def read(self, url, function, tries=15, *, settle: bool = True):
        """Open url and return `function`'s value once it is non-empty."""
        self.navigate(url, settle=settle)
        for _ in range(tries):
            time.sleep(2)
            value = self.evaluate(function)
            if value:
                return value
        shown = self.evaluate("() => document.title + ' | ' + document.body.innerText.slice(0, 300)")
        if any(word in shown for word in REFUSALS):
            raise SystemExit(f"Refused. Stop and report it: {shown}")
        raise SystemExit(f"Nothing to read. The page shows: {shown}")

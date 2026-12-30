"""Read pages through a browser-fleet Chrome, paced across runs.

For sites whose browser check or JavaScript rules out plain requests.
"""
import json
import os
import subprocess
import time

PAUSE = 5.0
REFUSALS = ("Too Many Requests", "Access denied", "Zugriff verweigert")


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


class Browser:
    def __init__(self, site, profile="family-tree"):
        self.site, self.profile = site, profile
        self.stamp = os.path.expanduser(f"~/.cache/family_tree/{site}_last_request")

    def __enter__(self):
        self.lease = fleet("fleet_acquire", owner=self.site, profile=self.profile)["lease_token"]
        return self

    def __exit__(self, *_):
        fleet("fleet_release", lease_token=self.lease)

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

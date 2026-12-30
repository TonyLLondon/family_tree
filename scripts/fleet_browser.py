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
    out = subprocess.run(
        ["mcpbundles", "local", "call", "browser-fleet", tool, json.dumps(args)],
        capture_output=True, text=True, timeout=180, check=True,
    ).stdout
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

    def read(self, url, function, tries=15):
        """Open url and return `function`'s value once it is non-empty."""
        self.pace()
        fleet("fleet_navigate", lease_token=self.lease, url=url, wait_until="load")
        for _ in range(tries):
            time.sleep(2)
            value = self.evaluate(function)
            if value:
                return value
        shown = self.evaluate("() => document.title + ' | ' + document.body.innerText.slice(0, 300)")
        if any(word in shown for word in REFUSALS):
            raise SystemExit(f"Refused. Stop and report it: {shown}")
        raise SystemExit(f"Nothing to read. The page shows: {shown}")

#!/usr/bin/env python3
"""Archives cantonales vaudoises (davel-vd.ch) fetcher.

`harvest` opens DAVEL in a browser-fleet Chrome, lets the page's JavaScript
check run, and stores the resulting cookie. `get` reuses that cookie for plain
requests, one at a time with a pause between runs. It stops on a refusal.

    scripts/davel.py harvest
    scripts/davel.py get URL -o FILE
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

BASE = "https://davel-vd.ch"
STATE = os.path.expanduser("~/.cache/family_tree/davel_session.json")
STAMP = os.path.expanduser("~/.cache/family_tree/davel_last_request")
PAUSE = 10.0


def fleet(tool, **args):
    cmd = ["mcpbundles", "local", "call", "browser-fleet", tool, "--"]
    cmd += [f"{k}={v}" for k, v in args.items()]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=True).stdout
    result = json.loads(json.loads(out)["content_text"])
    if not result.get("ok"):
        raise SystemExit(f"{tool} failed: {result}")
    return result


def harvest(_args):
    lease = fleet("fleet_acquire", owner="davel-harvest", profile="family-tree")["lease_token"]
    try:
        fleet("fleet_navigate", lease_token=lease, url=BASE + "/", wait_until="load")
        for _ in range(6):
            time.sleep(5)
            value = fleet(
                "fleet_evaluate",
                lease_token=lease,
                function="() => ({c: document.cookie, ua: navigator.userAgent})",
            )["value"]
            if "js_verified=" in value["c"]:
                break
        else:
            raise SystemExit("No js_verified cookie: the check did not clear.")
    finally:
        fleet("fleet_release", lease_token=lease)
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    fd = os.open(STATE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        json.dump({"cookie": value["c"], "ua": value["ua"]}, fh)
    print(f"Session saved to {STATE}")


def pace():
    try:
        wait = PAUSE - (time.time() - os.path.getmtime(STAMP))
    except OSError:
        wait = 0
    if wait > 0:
        time.sleep(wait)
    os.makedirs(os.path.dirname(STAMP), exist_ok=True)
    open(STAMP, "w").close()


def get(args):
    url = args.url if args.url.startswith("http") else BASE + "/" + args.url.lstrip("/")
    if not url.startswith(BASE + "/"):
        raise SystemExit("Only davel-vd.ch addresses are fetched.")
    if not os.path.exists(STATE):
        raise SystemExit("No session. Run: scripts/davel.py harvest")
    with open(STATE) as fh:
        session = json.load(fh)
    pace()
    request = urllib.request.Request(url, headers={"Cookie": session["cookie"], "User-Agent": session["ua"]})
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            final, body = response.geturl(), response.read()
    except urllib.error.HTTPError as err:
        if err.code == 404:
            raise SystemExit("Not found: HTTP 404. No such page.")
        raise SystemExit(f"Refused or failed: HTTP {err.code}. Stop and report it.")
    if "js_challenge" in final or b"Verifying your browser" in body[:4000]:
        raise SystemExit("Session expired (check page returned). Run: scripts/davel.py harvest")
    with open(args.output, "wb") as fh:
        fh.write(body)
    print(f"{len(body)} bytes -> {args.output}  ({final})")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("harvest").set_defaults(func=harvest)
    one = sub.add_parser("get")
    one.add_argument("url")
    one.add_argument("-o", "--output", required=True)
    one.set_defaults(func=get)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    sys.exit(main())

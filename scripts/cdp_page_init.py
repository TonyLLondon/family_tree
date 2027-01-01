#!/usr/bin/env python3
"""One-shot CDP Page.addScriptToEvaluateOnNewDocument via Chrome debug port.

Used when browser-fleet hub has not yet picked up ``fleet_add_init_script``.
Invoked with the browser-fleet venv Python (has ``websockets``).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
import urllib.error
import urllib.request


def _ws_url(debug_port: int, target_id: str) -> str:
    with urllib.request.urlopen(f"http://127.0.0.1:{debug_port}/json/list", timeout=15) as resp:
        targets = json.loads(resp.read().decode())
    for row in targets:
        if row.get("id") == target_id and row.get("webSocketDebuggerUrl"):
            return str(row["webSocketDebuggerUrl"])
    for row in targets:
        if row.get("type") == "page" and row.get("webSocketDebuggerUrl"):
            if target_id in (row.get("id") or "") or target_id in (row.get("url") or ""):
                return str(row["webSocketDebuggerUrl"])
    raise SystemExit(f"No CDP WebSocket for target {target_id!r} on port {debug_port}")


async def _run(debug_port: int, target_id: str, source: str) -> None:
    import websockets

    url = _ws_url(debug_port, target_id)
    async with websockets.connect(url, max_size=8 * 1024 * 1024) as ws:
        msg_id = 1

        async def send(method: str, params: dict | None = None) -> dict:
            nonlocal msg_id
            payload = {"id": msg_id, "method": method, "params": params or {}}
            msg_id += 1
            await ws.send(json.dumps(payload))
            while True:
                raw = await ws.recv()
                data = json.loads(raw)
                if data.get("id") == payload["id"]:
                    if data.get("error"):
                        raise SystemExit(f"CDP {method} failed: {data['error']}")
                    return data.get("result") or {}

        await send("Page.enable")
        result = await send(
            "Page.addScriptToEvaluateOnNewDocument",
            {"source": source, "runImmediately": False},
        )
        print(json.dumps({"ok": True, "identifier": result.get("identifier", "")}))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("debug_port", type=int)
    parser.add_argument("target_id")
    args = parser.parse_args()
    source = sys.stdin.read()
    if not source.strip():
        raise SystemExit("Pass init script source on stdin.")
    asyncio.run(_run(args.debug_port, args.target_id, source))


if __name__ == "__main__":
    main()
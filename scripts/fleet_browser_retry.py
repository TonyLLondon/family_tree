"""Bounded browser-check handling for fleet catalogue scripts.

One paced retry after a failed settle; capped page-read waits (avoids 15+ minute hangs).
"""
from __future__ import annotations

import sys
import time

import fleet_browser
from fleet_browser import Browser

MAX_SETTLE_SEC = 90
DEFAULT_PAGE_WAIT_SEC = 90


def retry_after_browser_check(
    browser: Browser,
    url: str,
    *,
    anticf_host: str,
    site_markers: tuple[str, ...] = ("Just a moment",),
    refuse_message: str,
) -> None:
    """Clear a browser check: settle + reload, else one fresh tab + reload; then refuse."""
    from fleet_challenges import CHALLENGE_MARKERS, settle_page

    markers = site_markers + CHALLENGE_MARKERS
    host = anticf_host.strip()

    def blocked() -> bool:
        blob = browser.evaluate(
            "() => (document.title || '') + '\\n' + ((document.body && document.body.innerText) || '').slice(0, 900)"
        )
        return any(m in (blob or "") for m in markers)

    def reload(*, settle: bool) -> None:
        browser.navigate(
            url,
            settle=settle,
            settle_timeout_sec=MAX_SETTLE_SEC,
            anticf_host=host,
            raise_on_settle_fail=False,
        )
        time.sleep(3)

    if not blocked():
        return

    time.sleep(fleet_browser.PAUSE)
    browser.focus()
    settle_page(browser.lease, timeout_sec=MAX_SETTLE_SEC, anticf_host=host, focus=True)
    reload(settle=True)
    if not blocked():
        return

    time.sleep(fleet_browser.PAUSE)
    browser.fresh_tab_reacquire()
    browser.resize(1440, 900)
    browser.focus()
    settle_page(browser.lease, timeout_sec=MAX_SETTLE_SEC, anticf_host=host, focus=True)
    reload(settle=True)
    if not blocked():
        return
    sys.exit(refuse_message)


def poll_evaluate(
    browser: Browser,
    url: str,
    js: str,
    *,
    anticf_host: str,
    browser_check_token: str = "BROWSER_CHECK",
    site_markers: tuple[str, ...] = ("Just a moment",),
    refuse_message: str,
    max_wait_sec: float = DEFAULT_PAGE_WAIT_SEC,
    ready,
) -> str:
    """Poll ``js`` until ``ready(text)`` or timeout. At most one browser-check retry."""
    deadline = time.time() + max_wait_sec
    check_retried = False
    while time.time() < deadline:
        time.sleep(2)
        text = browser.evaluate(js)
        if text == browser_check_token:
            if check_retried:
                sys.exit(refuse_message)
            check_retried = True
            retry_after_browser_check(
                browser,
                url,
                anticf_host=anticf_host,
                site_markers=site_markers,
                refuse_message=refuse_message,
            )
            continue
        if isinstance(text, str) and text.startswith("REFUSAL:"):
            sys.exit(text)
        if ready(text):
            return text if isinstance(text, str) else str(text)
    sys.exit(f"{refuse_message} (timed out after {int(max_wait_sec)}s of polling)")
#!/usr/bin/env python3
"""
Print `export FS_SESSION_BEARER=…` from the browser-fleet familysearch profile.

Implementation: projects/platform_sessions/runner/familysearch_session_env.py
See policies/familysearch-session-harvest.md
"""
from __future__ import annotations

import _platform_session_runner  # noqa: F401
from familysearch_session_env import main

if __name__ == "__main__":
    main()
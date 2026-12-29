#!/usr/bin/env python3
"""
Print `export BL_SESSION_BEARER=…` from the browser-fleet bl-catalogue profile.

Implementation: projects/platform_sessions/runner/british_library_session_env.py
See policies/bl-catalogue-session-harvest.md
"""
from __future__ import annotations

import _platform_session_runner  # noqa: F401
from british_library_session_env import main

if __name__ == "__main__":
    main()
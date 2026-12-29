"""Resolve projects/platform_sessions/runner for legacy scripts/* shims."""
from __future__ import annotations

import sys
from pathlib import Path

RUNNER = Path(__file__).resolve().parents[1] / "projects" / "platform_sessions" / "runner"
if str(RUNNER) not in sys.path:
    sys.path.insert(0, str(RUNNER))
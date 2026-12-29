"""Insert runner dir on sys.path for `shared` and provider modules."""
from __future__ import annotations

import sys
from pathlib import Path

RUNNER = Path(__file__).resolve().parent
if str(RUNNER) not in sys.path:
    sys.path.insert(0, str(RUNNER))

REPO_ROOT = RUNNER.parents[2]
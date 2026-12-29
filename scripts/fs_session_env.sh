#!/usr/bin/env bash
# shellcheck disable=SC2091
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON="${ROOT}/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
  PYTHON=python3
fi
exec "$PYTHON" "$ROOT/scripts/fs_session_env.py" "$@"
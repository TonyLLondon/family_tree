#!/usr/bin/env bash
# Local family-history site on port 4000, in its own tmux server so it outlives
# the agent thread and any task time limit. Policy: policies/local-dev-server.md
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT=4000
SOCK=family-tree-web # private tmux socket: never touches other sessions
SESSION=web
LOG="$HOME/Library/Logs/family-tree-web.log" # same path from any thread

tm() { tmux -L "$SOCK" "$@"; }
running() { tm has-session -t "$SESSION" 2>/dev/null; }
listener() { lsof -nP -tiTCP:"$PORT" -sTCP:LISTEN 2>/dev/null | head -1; }

start() {
  if running; then echo "already running: http://localhost:$PORT"; return; fi
  if [ -n "$(listener)" ]; then
    echo "port $PORT is held by another process (pid $(listener)); not touching it" >&2
    return 1
  fi
  : >"$LOG"
  tm new-session -d -s "$SESSION" -c "$ROOT/web" "npm run dev 2>&1 | tee '$LOG'"
  for _ in $(seq 60); do
    if curl -s -o /dev/null --max-time 60 "http://localhost:$PORT/"; then
      echo "started: http://localhost:$PORT (log $LOG)"
      return
    fi
    sleep 1
  done
  echo "did not answer; see $LOG" >&2
  return 1
}

stop() {
  if running; then tm kill-session -t "$SESSION"; fi
  for _ in $(seq 20); do [ -z "$(listener)" ] && break; sleep 0.5; done
  echo "stopped"
}

case "${1:-status}" in
  start) start ;;
  stop) stop ;;
  restart) stop; start ;;
  # Clears the dev cache: the fix for every page returning 404 or stale output.
  clean) stop; rm -rf "$ROOT/web/.next/dev"; start ;;
  status)
    if running; then echo "running: http://localhost:$PORT (log $LOG)"; else echo "not running"; fi ;;
  logs) tail -n "${2:-40}" "$LOG" ;;
  *) echo "usage: $0 {start|stop|restart|clean|status|logs}" >&2; exit 2 ;;
esac

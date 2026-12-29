---
slug: local-dev-server
status: approved
---

# Local dev server

Agents run the local site with [`scripts/web_dev.sh`](../scripts/web_dev.sh). It puts the server in its own tmux session, so it keeps running after a command, a thread or a background time limit ends.

| Command | Use |
|---------|-----|
| `scripts/web_dev.sh status` | Check first; reuse a running server |
| `scripts/web_dev.sh start` | Start on <http://localhost:4000> |
| `scripts/web_dev.sh restart` | Page output looks stale after an edit |
| `scripts/web_dev.sh clean` | Every page returns 404, or restart did not help |
| `scripts/web_dev.sh stop` | Stop it |
| `scripts/web_dev.sh logs` | Recent server output |

| Do | Don't |
|----|-------|
| Use the script for any long-running local site | Run `npm run dev` as an agent background task, or with `&` / `nohup` |
| Leave it running when the work ends | Stop or kill servers belonging to other projects |
| After `next build`, run `clean` before browsing locally | Restart it just because a thread is finishing |

The server does not survive a reboot; run `start` again.

---
slug: browser-checks
status: approved
---

# Browser checks

Approved 1 January 2027.

A browser check is a job for the **Script Builder** thread. When a site shows one ("Just a moment…", a Cloudflare page, a CAPTCHA or a verification page), send it to Script Builder to work out an automated step, and carry on with the research.

## What the message says

- the site, the exact address and what it holds
- the ancestor and question it serves
- what the check looked like, when it appeared, and how the page was requested
- the existing script, if there is one, and the browser profile it uses
- one search or page to test with, and the result expected

## What Script Builder does

1. Works out a step that passes the check on its own, starting from [`scripts/fleet_challenges.py`](../scripts/fleet_challenges.py) and a named browser profile for the site.
2. Builds it into the site's script, so every later run uses it.
3. Lists the script in [`AGENTS.md`](../AGENTS.md), records the step in [automated-source-access.md](automated-source-access.md), and reports back to the thread that asked.

The research thread then goes back to the page it needed.

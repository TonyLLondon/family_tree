---
slug: incremental-local-commits
status: approved
---

# Incremental local commits (no deploy or push prompts)

When the user directs **commit as you go** (or equivalent: commit logical batches, don’t wait until the end), agents **create local git commits** as coherent units of work finish—without asking permission before each commit.

## Committing

| Rule | Detail |
|------|--------|
| **Batch shape** | One commit per reviewable slice: e.g. policy + scripts, one corpus cluster, tree + tracker + related `people/`, a story + sidecar + context images. |
| **Safety** | Never commit secrets (`.env`, live bearer tokens, lease files, cookies). Follow the repo git safety rules: no force-push, no hook skips, no amend after push unless explicitly requested. |
| **Hygiene** | After changes that affect the site mirror or corpus links, run `make preflight` (or `make preflight-full` when JSON/identity changed) before committing when practical; fix link failures rather than landing broken `reference.md` links. |
| **Default when not directed** | If the user has **not** enabled commit-as-you-go for the task, **do not commit** until they explicitly ask—same as general Cursor git guidance. |

## No deploy or push prompts

| Do | Don’t |
|----|--------|
| Report factual git state when useful (“branch is N commits ahead of `origin/main`”) | End turns with “say when to push”, “ready to deploy?”, “want me to push?” |
| Push or open a release **only** when the user explicitly asks in that thread | Run `git push` because work is done or preflight passed |
| Mention `make preflight` as a **pre-push** step only when the user is already discussing push or production | Treat Vercel deploy as an agent action; production updates on **their** push to `main` |

Deploy and remote update stay **user-initiated**. Agents finish the vault or code work, commit locally if directed, and stop.

## Closing messages

**Proposed next steps** in `AGENTS.md` still apply: name useful **agent** follow-on tasks per [agent-next-steps.md](agent-next-steps.md).

Do **not** use proposed next steps—or ad-hoc sign-offs—to solicit push or deploy. If the task is complete, say so and offer substantive next work, not a release checklist, unless the user asked about shipping.

## Overrides

The user may narrow or widen behavior in the same thread (“no commits until I review”, “push when preflight passes”). That thread instruction wins over this policy for that session.
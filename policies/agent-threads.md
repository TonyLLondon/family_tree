---
slug: agent-threads
status: approved
---

# Agent threads

How an AI thread creates and controls other threads for this repository.

## When

Agents may delegate tasks to Haiku threads without being asked each time. This is the main way to hand off work in this repository, because Haiku is cheaper. Keep judgment with the creating thread: give a Haiku thread bounded work such as searches, counts, transcription drafts and checks.

## No worktrees

This project does not use git worktrees. Every thread works in the main checkout. Do not set a worktree `workspaceStrategy` or `isolation: "worktree"`.

## Model

Default to Claude Ultra Haiku (provider instance `claudeAgent_ultra`, model `claude-haiku-5-5`) unless the user names another.

## Groups

| Group | Holds | Id |
|-------|-------|----|
| **Family Tree** | Chat threads the user works in | `44a53e38-1cda-4a84-8aad-5cd26c37d07e` |
| **Family Tree Workers** (icon: lucide `bot`, gray) | Background threads and subagents that agents start | `726191fa-c515-46ae-be27-9aa3e52aaaed` |

Pass the name, id and icon exactly as shown.

A new thread joins its creator's group, so every worker has to be moved:

1. After creating a worker, `ungroup` it, then `group` it into Family Tree Workers (`t3_thread_group`).
2. Do the same for subagents, which are not grouped automatically.
3. List the threads and confirm their group.

Never move the user's chat threads into the workers group.

The user wants the workers group collapsed by default. No agent tool can set that, so do not restyle the app to imitate it.

## Create

Use `t3_thread_launch` with a clear title and a `clientRequestId`. Use `create_threads` only for batches whose results you do not need back.

The prompt must stand alone: the task, the files to read, what may be edited, and what to return.

## Briefing a worker

The first round of broad briefs (a whole country or a long list per thread) left most of each list untouched. Brief narrowly.

- **Three or four people per thread**, one family line, each given by tree id and name.
- State what is already known, where to look, and what counts as done.
- Require an outcome for **every named person**: found (with the record), or not found (with where it was searched).
- Give each file to one thread only. Say which threads are running beside it.
- A log of searches that found nothing goes in `research/`, never in `sources/corpus/`; so do our own old tree exports, catalogue listings and records that were not read: a corpus link makes the checker count the page as sourced.
- **One FamilySearch thread at a time**, and one thread per paced archive (DAVEL, bmdregisters).
- Say what a refusal is: HTTP 403 or 429, a block page, a CAPTCHA or a terms notice. A 404, 410 or 5xx is an error: note it and move to the next source.
- Keep tree changes with the creator: a worker proposes parent links and vitals in its report and does not edit `family-tree.json` or commit.
- Warn that the checkout may hold other threads' uncommitted changes.

## Waiting

Set `notifyOnCompletion: true` on `t3_thread_launch`, then end the turn. The app wakes the creating thread once, when the child's first run ends. Never `sleep` or poll for a thread.

The option exists only at launch, so use `t3_thread_launch` rather than `create_threads` when the results are needed. For a later run started with `t3_thread_send`, use `t3_thread_wait`. Subagents started with `delegate_task` report back on their own.

## Writing in the shared checkout

A new thread shares this checkout and inherits your permissions. Threads may write, including several at once: the vault is mostly prose and data, not code, so there is no need to make a thread read-only.

- Make targeted edits to the file as it is now. In shared files such as `family-tree.json` and `sources/acquisition/queue.yaml`, never write back a copy read earlier.
- Commit only the files you changed, by name. `git add -A` picks up other threads' work in progress. Before committing a file, read its diff: it may carry another thread's edits.
- Keep downloads and scratch files out of the repository.
- Commit and push rules still apply.

## Control

| Need | Tool |
|------|------|
| Wait for a later run | `t3_thread_wait` with the `runId`; one call lasts at most 45 seconds (see Waiting) |
| Read results | `t3_thread_read` |
| Get structured data back | `outputSchema` on `t3_thread_send` |
| Add a later turn | `t3_thread_send`, mode `queue`; list, edit or cancel it with `t3_queue` |
| Correct the running turn | mode `steer` (a running shell command moves to the background and keeps running) |
| Replace the running turn | mode `restart` |
| Stop | `t3_thread_interrupt` for a thread, `task_cancel` for a subagent |
| Rename, change effort | `t3_thread_update`, `t3_thread_configure` |

Agents have no control over iOS notifications for a thread.

## Check the work

The creating thread verifies what a Haiku thread returns against the files or records before using it. Never change a parent link or a vital on a child's word alone.

## Finish

Settle finished threads. Do not archive or delete them unless asked.

## Untested

Answering a child's pending question, approval-required mode and scheduled runs have not been tried. Test before relying on them, and propose an update to this policy.

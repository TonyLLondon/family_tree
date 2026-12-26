---
slug: self-improving
status: approved
---

# Self-improving

An AI thread working in this repository must **propose** policies. It may **use** a policy only after approval.

## Propose

When the work reveals a durable rule — how to resolve a conflict, how to file evidence, how to edit the tree, how agents should behave — the thread proposes a policy.

A proposal names:

- a **slug** (`policies/<slug>.md`)
- the rule in plain language
- why it is needed
- what it would change in current practice

Propose in the thread. Do not treat the proposal as already in force.

## Approval

A policy is usable only after explicit approval in the thread.

Until that approval:

- do not write the proposal into `policies/` as an approved policy
- do not follow the proposal as if it were already policy
- do not edit `AGENTS.md` to list the new slug

After approval:

1. Write or update `policies/<slug>.md`.
2. Add or refresh the slug row in the **Policies** table in `AGENTS.md`.

Existing approved policies stay in force. Changing one also needs approval.

## Scope

This policy covers operating rules for the vault and for AI threads. It does not replace evidence standards already written in `AGENTS.md`. Genealogy facts still rest on records; a policy does not invent a parent link or a date.

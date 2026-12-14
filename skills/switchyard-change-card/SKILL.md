---
name: switchyard-change-card
description: Writes a half-page change card for a small, low-risk change in the light lane, with intent, acceptance checks, the files expected to change and the triggers that would send it to the full lane. Use when switchyard triage chose the light lane, or when the user asks for a small fix, label change, bug fix or tweak with a clear outcome.
---

# Switchyard change card (light lane)

The change card replaces the brief, spec, design and story for work that passed all six triage questions. It takes minutes to write and one glance to approve.

## Entry gate
- The ledger row says lane `light` with six yes answers. If any answer is no, stop and send it to `switchyard-brief`.
- Read `.switchyard/context.md` and only the files the change touches.

## Steps
1. Fill `templates/change-card.md`. Keep the whole card under 30 lines.
2. Write the intent as one observable outcome.
3. Write one to four acceptance checks, each with setup, action and expected result.
4. List the files you expect to touch. This list drives the escalation test.
5. Copy the escalation triggers into the card. Do not shorten them.
6. State how a person undoes the change, usually one commit.

## Checkpoint (C-light)
One screen: intent, checks, expected files, undo. The person approves, steers, overrides or takes over.

## Task graph
Lay out a small task graph for this phase: plan, do, check that each CHG check is observable and that the change still fits the light lane, and loop back when a check fails. Give each node an exit condition and a loop cap, and escalate to a person when a cap is hit, as described in the switchyard skill's `references/task-graphs.md`. Stay inside your context pack.

## Checkpoint protocol
Stop here and show the person: what changed since the last checkpoint, the decisions only they can make, every assumption tagged [confirm], and the exit checklist with its result. They can:
- approve: they set `status: approved` and fill `approved_by` and `approved_on`. You never set approved yourself.
- steer: they comment, you revise, `rev` goes up by one, and you stop at the checkpoint again.
- override: they state the decision. Record it as "overridden by <name>" in the handoff block and continue from it.
- take over: they edit the artifact or do the step by hand. Re-run the entry gate on their version, then continue.

## Context
If the wiki exists, read its index and take a context pack of at most 8 wiki pages for this phase before opening full artifacts.

## File into the wiki
If the wiki exists, file this artifact with the switchyard-wiki skill when it reaches the checkpoint, and again after approval. Read the wiki index first and update an existing page instead of adding a duplicate.

## Check the ledger
Before you finish, run the ledger check from the project root:

```
python3 ../switchyard/scripts/ledger_check.py .
```

It reports illegal status changes, approvals not made by a person, stale pins, missing handoff blocks, long read lists, fix rounds past the limit of two, and lane overrides without a name. Fix every ERROR that your step caused, or report it to the person if only they can fix it, for example by approving. Warnings are for the person to judge.

## Exit checklist
1. One outcome, observable.
2. At least one check that a reviewer who did not build it can run.
3. Expected files listed.
4. Undo path stated.
5. Status `approved` by a person.

---
name: switchyard-brief
description: Turns a rough idea, request or problem into a one-page brief with the intent, the people affected, what must not change, what is out of scope and the assumptions to confirm. Use at the start of the full lane, when a request is vague, or when someone asks whether something is worth building. The analyst role of Switchyard.
---

# Switchyard brief (analyst)

The brief fixes the intent before anyone designs or builds. It is short on purpose. If it needs more than a page, the work probably needs splitting.

## Entry
- A request, notes or a transcript, and a ledger row with lane `full`.
- No upstream artifact. If the request came from a promoted change card, start from its summary.

## Steps
1. Read the request and any linked material. Read the repository only enough to say what exists today.
2. List what you do not know. Resolve what the repository, docs or links can answer. Keep the rest as questions.
3. Ask the person at most five questions, most important first, each with your recommended answer. Skip any you can answer yourself.
4. Fill `templates/brief.md`. State intent as an outcome a person can observe, not a feature name.
5. Write "What must not change" from the code you read, not from guesses.
6. Tag every assumption [confirm: <who>].
7. Write the summary last, then the handoff block.

## Revision mode
Revision mode: when `switchyard-replan` routes here, edit the artifact in place, raise `rev`, keep every ID (never renumber), and list the changed IDs in the handoff block.

## Checkpoint (C1)
The person decides whether this is worth building and whether the intent is right.

## Task graph
Lay out a small task graph for this phase: plan, do, check that every brief success check is testable and that the intent, what must not change and out of scope are filled, and loop back when a check fails. Give each node an exit condition and a loop cap, and escalate to a person when a cap is hit, as described in the switchyard skill's `references/task-graphs.md`. Stay inside your context pack.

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
1. Intent is one outcome, observable, without naming a solution.
2. Who is affected is named, with the situation they are in.
3. "What must not change" has at least one entry, or says "nothing found" with the files checked.
4. Out of scope is explicit.
5. Every assumption is tagged and every open question has an owner.
6. Status is `approved` by a person before `switchyard-spec` starts.

---
name: switchyard-architecture
description: Records the technical decisions a feature needs as short decision records, with options, the choice, the cost and how to check it, plus the interfaces and test strategy stories must respect. Use after the spec is approved in the full lane, when a change touches shared contracts, data or dependencies, or when a review says a design decision was wrong. The architect role of Switchyard.
---

# Switchyard architecture (architect)

Decide only what the stories need to agree on. Anything a single story can decide alone stays in that story.

## Entry gate
- The spec is `approved` and its exit checklist passes.
- Read the spec summary and handoff, then `.switchyard/context.md`. Open code only to confirm what you will rely on.
- If an interaction artifact already exists, read its summary. Any state that forces a data or interface decision becomes a decision record here, and an open question in both handoff blocks.

## Steps
1. List the decisions the spec forces: new or changed interfaces, data shape, dependencies, state ownership, failure handling, migration. Drop any that the existing code already settles, and cite the file.
2. For each real decision, fill one record from `templates/decision-record.md`: the options (at least two, including "do less"), the choice, the cost you accept, and a check that would show the choice was wrong.
3. Write the interfaces stories must respect as signatures or example payloads, not prose.
4. Write the test strategy: which requirement IDs get automated checks, at which level, and which are manual or judged.
5. List risks with the earliest story that would expose them. Put the riskiest vertical slice first in the slicing hint.
6. Write the summary and handoff.

## Revision mode
Revision mode: when `switchyard-replan` routes here, edit the artifact in place, raise `rev`, keep every ID (never renumber), and list the changed IDs in the handoff block.

## Checkpoint (C3)
Ask the person to approve the decisions that are expensive to reverse. Name them. Cheap, reversible decisions can pass with a glance.

## Task graph
Lay out a small task graph for this phase: plan, do, check that every requirement ID is covered by a decision, an interface or a test level, and loop back when a check fails. Give each node an exit condition and a loop cap, and escalate to a person when a cap is hit, as described in the switchyard skill's `references/task-graphs.md`. Stay inside your context pack.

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
1. Every decision record has two or more options and a named cost.
2. Interfaces are concrete enough to code against.
3. Every automated requirement check has a test level assigned.
4. Each record cites the requirement or constraint IDs that force it.
5. A slicing hint names the riskiest slice.
6. Status `approved` by a person.

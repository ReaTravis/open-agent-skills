---
name: switchyard-slice
description: Breaks an approved spec and design into ordered, independently verifiable stories, each with a short read list so a fresh session can build it without loading everything. Use in the full lane after design is approved, when a story is too large or the wrong shape, or when a replan reshapes the queue. The planner role of Switchyard.
---

# Switchyard slice (planner)

A story is one capability a person can see working. It is sized so one fresh build session can finish it and one review can judge it.

## Entry gate
- The spec and design are `approved`. `interaction` is approved too, or marked not needed in the ledger.
- Read every upstream summary and handoff. Open full sections only to cite them.
- Reconcile design and interaction: if they make conflicting decisions or leave a shared open question, stop and send it to `switchyard-replan` at the design layer.

## Steps
1. Propose slices by capability, riskiest first. A slice must be demonstrable on its own. Setup and tests belong inside the story that needs them.
2. Split any story that needs "and" to describe it, or that would exceed roughly 300 changed lines.
3. Write each story from `templates/story.md` with:
   - Covers: the requirement and check IDs it must satisfy.
   - After: stories it depends on.
   - Read list: at most eight entries, each a wiki page, an artifact ID with section anchors, or a file path. Prefer wiki pages, written as wiki:page-id. This is the only context the builder loads by default.
   - Done when: the checks a reviewer will run.
   - Out of scope for this story.
4. Check coverage. Every requirement check appears in exactly one story, or the gap is stated.
5. Order the queue by dependency, then risk. Mark stories that need a person outside the code (hardware, accounts, approvals) as `human`.
6. Write the queue into the ledger.
7. When two or more stories could be built at the same time, hand the approved queue to `switchyard-waves`, which groups them into waves and tracks. Sequential work can skip waves.

## Task graph
Lay out a small task graph for slicing: plan the slices, write the stories, check that every requirement check in the spec is covered by exactly one story, and loop back when coverage fails. Give each node an exit condition and a loop cap, as in the switchyard skill's `references/task-graphs.md`. Keep each story's Covers list exact, because the builder's requirement trace is checked against it.

## Revision mode
Revision mode: when `switchyard-replan` routes here, edit the artifact in place, raise `rev`, keep every ID (never renumber), and list the changed IDs in the handoff block.

## Checkpoint (C4)
Show the queue as a table: order, title, covers, after, read-list length. The person can reorder, merge, split or cut.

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
1. Coverage is complete, with no check covered twice without a reason.
2. Every story has a read list of eight entries or fewer.
3. Each story is one capability and fits one session.
4. Dependencies form a graph with no cycle.
5. Each story's "Done when" is checkable by someone who did not build it.
6. Story status `approved` by a person before build begins.

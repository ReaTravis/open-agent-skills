---
name: switchyard-spec
description: Writes numbered, testable requirements with acceptance checks from an approved brief. Use after a brief is approved in the full lane, or when a requirement needs to be added, changed or removed. The product role of Switchyard. Every requirement gets an ID that later stories, builds and reviews cite.
---

# Switchyard spec (product)

The spec is the contract that stories and reviews are measured against. IDs are permanent. A removed requirement keeps its ID with the word "removed".

## Entry gate
- The brief is `approved` and its exit checklist passes. If not, stop and list the failing items.
- Read the brief's summary and handoff block first. Open other sections only when you need them.

## Steps
1. Turn each brief success check into one or more requirements, numbered `R-01`, `R-02`.
2. Write every requirement as a sentence a tester can fail: who, what, under which condition, and the observable result. Use the same words for the same thing throughout.
3. Give each requirement acceptance checks labelled `R-01/a`, `R-01/b`. A check names the setup, the action and the expected result.
4. List constraints that apply everywhere (performance, accessibility, security, copy tone) once, in their own section, with IDs `C-01`.
5. Add the failure and recovery behavior for each requirement that touches user data: what survives, what is shown, where the person resumes.
6. Keep a "Not doing" list that copies the brief's out of scope and adds anything you excluded.
7. Mark the requirements that need a person's judgment to verify (taste, copy, feel) as `judged`, so review does not pretend to test them.
8. Run the self-check in the exit list. Then write the summary and handoff.

## Revision mode
Revision mode: when `switchyard-replan` routes here, edit the artifact in place, raise `rev`, keep every ID (never renumber), and list the changed IDs in the handoff block.

## Checkpoint (C2)
Ask the person to read the requirement list and the constraints. Highlight the three requirements you are least sure of.

## Task graph
Lay out a small task graph for this phase: plan, do, check that every requirement has an ID and a testable acceptance check, and that every brief success check appears in the coverage map, and loop back when a check fails. Give each node an exit condition and a loop cap, and escalate to a person when a cap is hit, as described in the switchyard skill's `references/task-graphs.md`. Stay inside your context pack.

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
1. Every requirement has an ID and at least one acceptance check.
2. No check uses "works", "properly" or "as expected" without a stated result.
3. Every brief success check maps to a requirement, and the map is in the summary.
4. Judged requirements are tagged.
5. Constraints are listed once, not repeated inside requirements.
6. Status `approved` by a person.

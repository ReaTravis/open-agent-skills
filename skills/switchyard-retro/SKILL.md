---
name: switchyard-retro
description: Closes a finished epic or feature by reading the ledger and review history, summarizing what was learned, and proposing updates to the project context so the next run starts better. Use when every story in an epic is done, when a person asks for a retrospective, or after a light-lane change that needed an escalation.
---

# Switchyard retro

A retro is useful when it changes a file. This one ends with edits to the project context, or with a stated reason that none were needed.

## Entry gate
- Every story in scope is `done`, or the person says to close early and lists what is left.
- Read the ledger rows for the scope, every review report's findings table, and every replan note.

## Steps
1. Count, from the ledger: review rounds per story, replans, light-lane escalations, context escapes, and stories whose read list changed.
   When the project uses waves, also count the out-of-pack rate per wave: rows in the Out-of-pack reads table divided by tracks built in that wave. A rising rate, or one track with several rows, is evidence that the slicing or the pack was wrong.
   Also count escalation rows from loop-cap hits, and requirement trace entries that were missing, failing or without evidence.
2. Find patterns. A finding with the same origin layer three times is a pattern. Group findings by the role that wrote the artifact at that origin layer, so a repeated flaw can be traced to one role's skill. A story with many context escapes is also a pattern. So is a wave whose out-of-pack rate is above one read per track, or higher than the wave before it.
3. For each pattern, propose one change: a line in `.switchyard/context.md` (hard rule or known trap), a spec or story template tweak, or a triage question that would have caught it. Cite the evidence. When a pattern belongs to one role, propose it as a candidate for that role's skill and point to the self-improvement notes in the switchyard skill's references.
4. Draft the retro from `templates/retro.md` in one page.
5. List what was left undone and who owns it.

## Checkpoint (C6)
The person approves each proposed edit separately. Apply only approved ones.

## Task graph
Lay out a small task graph for this phase: plan, do, check that every proposal cites evidence and names the file it changes, and loop back when a check fails. Give each node an exit condition and a loop cap, and escalate to a person when a cap is hit, as described in the switchyard skill's `references/task-graphs.md`. Stay inside your context pack.

## Checkpoint protocol
Stop here and show the person: what changed since the last checkpoint, the decisions only they can make, every assumption tagged [confirm], and the exit checklist with its result. They can:
- approve: they set `status: approved` and fill `approved_by` and `approved_on`. You never set approved yourself.
- steer: they comment, you revise, `rev` goes up by one, and you stop at the checkpoint again.
- override: they state the decision. Record it as "overridden by <name>" in the handoff block and continue from it.
- take over: they edit the artifact or do the step by hand. Re-run the entry gate on their version, then continue.

## Wiki
If the wiki exists, run a wiki lint pass, read the wiki log for the scope, and file the approved retro edits into the wiki.

## Check the ledger
Before you finish, run the ledger check from the project root:

```
python3 ../switchyard/scripts/ledger_check.py .
```

It reports illegal status changes, approvals not made by a person, stale pins, missing handoff blocks, long read lists, fix rounds past the limit of two, and lane overrides without a name. Fix every ERROR that your step caused, or report it to the person if only they can fix it, for example by approving. Warnings are for the person to judge.

## Exit checklist
1. Counts match the ledger.
2. Every proposal cites evidence and names the file it changes.
3. Approved edits are applied. Declined ones are logged with the reason.
4. Leftovers have owners.
5. Ledger rows for the scope are marked closed.

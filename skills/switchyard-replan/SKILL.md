---
name: switchyard-replan
description: Handles a change that invalidates earlier work, such as a review verdict of reslice, redesign, respec or rebrief, a builder escalation, new information from the person, or a light-lane change that outgrew its card. Finds the earliest layer that is wrong, marks it and everything downstream stale, and routes to the owner skill. Use whenever work needs to go back instead of forward.
---

# Switchyard replan

Going back is normal. The job here is to go back to the right place, once, with the reason written down.

## Entry
One of these triggers, each with its source artifact:
- A review verdict of reslice, redesign, respec or rebrief.
- A builder escalation (contract change, ambiguity, contradiction, too many files).
- A change request or new fact from the person.
- A light-lane escalation trigger from a change card.

## Steps
1. Read the trigger and its evidence. Do not read the whole tree.
2. Find the origin layer: the earliest artifact in the chain (brief, spec, design, interaction, story) where the first wrong thing lives. If two layers disagree, the earlier one wins until a person says otherwise.
3. Write a replan note from `templates/replan-note.md`: what changed, why, the origin layer, and the artifacts affected.
4. Update the ledger. Set the origin artifact to `stale`. Walk the `upstream` links and set every downstream artifact to `stale`. Built code stays as it is, and build reports and review reports keep their status because they record what happened. Mark built stories "revalidate" or "rebuild" based on whether the changed lines are in their read list.
5. Increment the loop count on the work item.
6. Route to the owner skill of the origin layer, in its revision mode, with the replan note as input. The owner revises the origin artifact, and the person approves it again.
7. After approval, each downstream owner revalidates by diff: read only what changed upstream and decide whether the artifact is untouched, needs edits, or needs a rewrite. Untouched artifacts return to `approved` only after a person confirms.

## Light-lane escalation
Create a full-lane ledger row. The change card becomes the seed of the brief: copy its intent and checks into the brief's summary, and set the card to `stale` with a pointer. Keep the work already built if the person agrees it is still valid.

## Checkpoint (C-replan)
Required when any of these holds: the origin layer is the brief or spec, the loop count is three or more, or the replan discards built work. Otherwise show the note and continue unless the person objects.

## Task graph
Lay out a small task graph for this phase: plan, do, check that the origin layer is the earliest one that is wrong and that every downstream artifact is marked stale, and loop back when a check fails. Give each node an exit condition and a loop cap, and escalate to a person when a cap is hit, as described in the switchyard skill's `references/task-graphs.md`. Stay inside your context pack.

## Checkpoint protocol
Stop here and show the person: what changed since the last checkpoint, the decisions only they can make, every assumption tagged [confirm], and the exit checklist with its result. They can:
- approve: they set `status: approved` and fill `approved_by` and `approved_on`. You never set approved yourself.
- steer: they comment, you revise, `rev` goes up by one, and you stop at the checkpoint again.
- override: they state the decision. Record it as "overridden by <name>" in the handoff block and continue from it.
- take over: they edit the artifact or do the step by hand. Re-run the entry gate on their version, then continue.

## Wiki
If the wiki exists, mark wiki pages that cite a stale artifact as stale, then file the replan note with the switchyard-wiki skill.

## Check the ledger
Before you finish, run the ledger check from the project root:

```
python3 ../switchyard/scripts/ledger_check.py .
```

It reports illegal status changes, approvals not made by a person, stale pins, missing handoff blocks, long read lists, fix rounds past the limit of two, and lane overrides without a name. Fix every ERROR that your step caused, or report it to the person if only they can fix it, for example by approving. Warnings are for the person to judge.

## Exit checklist
1. One origin layer named, with the evidence.
2. Every downstream artifact is stale in the ledger.
3. Loop count updated.
4. The owner skill is named as the next step.

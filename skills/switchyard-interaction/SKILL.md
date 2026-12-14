---
name: switchyard-interaction
description: Designs the user-visible states, flows and copy for a change before it is sliced, including empty, loading, error, partial, recovered and handed-off states, with a clear note on what the person sees and can do in each. Use in the full lane only when the work adds or changes UI, or when a review finds a missing or confusing state. The interaction designer role of Switchyard.
---

# Switchyard interaction (interaction designer)

A spec says what must be true. This skill says what the person sees while it becomes true, and what they can do when it goes wrong.

## Entry gate
- The spec is `approved`. Skip this skill when no requirement touches what a person sees or does, and write "not needed" in the ledger with the reason.
- Read the spec summary and handoff, then the existing screens or components the change touches.
- This skill runs alongside `switchyard-architecture`. If a design artifact exists, read its summary. A state that needs a data or interface decision the design does not make becomes an open question in both handoff blocks.

## Steps
1. List the moments: each requirement that changes what a person sees, with the situation they are in.
2. For each moment fill a state table row from `templates/interaction.md`: trigger, what is shown, what the person can do next, what is preserved, and the exact copy.
3. Cover the unhappy states for every moment: empty, loading, slow, failed, partial, conflicting, and what happens after the person leaves and returns.
4. Where a system acts on the person's behalf, say who is in control at each step and how the person can pause, check, override or take over.
5. Reuse existing components and tokens by name. Mark anything new as new, with the reason.
6. Describe each flow in plain steps. Add a diagram or sketch link only if it settles a disagreement words cannot.
7. Tag every state that needs a person's eye on a real screen as `judged`.

## Revision mode
Revision mode: when `switchyard-replan` routes here, edit the artifact in place, raise `rev`, keep every ID (never renumber), and list the changed IDs in the handoff block.

## Checkpoint (C3b)
Ask the person to walk the states in order, as the user would. Highlight any state you invented that the spec did not ask for.

## Task graph
Lay out a small task graph for this phase: plan, do, check that every user-visible requirement has its states, including failure and recovery, and loop back when a check fails. Give each node an exit condition and a loop cap, and escalate to a person when a cap is hit, as described in the switchyard skill's `references/task-graphs.md`. Stay inside your context pack.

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
1. Every UI requirement maps to at least one moment.
2. Each moment lists its unhappy states, or says why none apply.
3. Copy is written, not described.
4. New components are marked new, with a reason.
5. Control handoffs between system and person are explicit.
6. Status `approved` by a person.

---
name: switchyard-build
description: Implements one approved story or change card in a fresh session, loading only its read list, running the checks and writing a build report that stops at built. Use when a story or change card is approved and unblocked, when review sent a story back with findings, or when the user says to build the next ready item. The builder role of Switchyard.
---

# Switchyard build (builder)

One goal per session, in a fresh chat. The builder never marks anything done.

## Entry gate
- The story or change card is `approved`, and every upstream artifact it cites is not `stale` and still at the revision the story pins.
- Each dependency is `done`, or `built` with an accept verdict from review. The person can mark it done later.
- If the item came back from review, read the review report's finding list first. Fix only those findings and anything they force.
- Load `.switchyard/context.md` and the item's read list. Nothing else by default. A wiki:page-id entry means that page under `.switchyard/wiki/pages/`. If that page is stale, check the artifact it cites. If the context file is missing, continue and say so in the report.

## Steps
1. Restate the goal and the checks you must satisfy in three lines. If you cannot, stop and ask.
2. Record the baseline: current revision, and which tests pass before you start. Without version control, keep a copy of the files you will change.
3. Make a short plan of tasks. Tasks live in the build report, not in a new artifact.
4. Implement one task at a time. Run the narrowest relevant test after each.
5. If you need context outside the read list, open it and log a context escape: what you opened and why. Many escapes mean the story was sliced badly. Say so in the report.
6. Stop and escalate if a trigger fires: more files touched than expected, an external contract has to change, a requirement is ambiguous or contradicts another. Do not decide it silently. Use `switchyard-replan`.
7. Run the full verification the story names. Paste the commands and their real results into the report. Never write "passes" without a run.
8. If the story lists human steps, finish the code side, list what the person must still do under "Human steps remaining" in the report, and do not claim they are done.
9. Do a self-check against each "Done when" line, then write the report from `templates/build-report.md`, including the task graph and the requirement trace. Set the story to `built` only when every requirement it covers is pass with evidence in the trace.

## Tracks and waves
When the story belongs to a track in a wave plan (`WAVES-<epic>.md`):
- Work in the track's own git worktree and branch, and change only the paths the track owns. A needed change outside them is an escalation to `switchyard-replan`.
- Load only the track's context pack. Each read outside it is one row in the ledger's Out-of-pack reads table, with the track such as W2A.
- Before the track starts building, the previous wave's gate must be approved by a person.
- After the track's stories are built and reviewed, write `.switchyard/RESULT-W<wave><track>.md` from the switchyard-waves skill's `templates/track-result.md`. Return that result, never the transcript.
- Do not merge your track. The integration owner named in the plan does that at the wave gate.

## Task graph and requirement trace
Before step 1, write a small task graph for this story or change card: plan, do, check against the requirement IDs it covers, and loop back to do when a check fails. Follow the switchyard skill's `references/task-graphs.md` and start from `templates/task-graph.md`. Keep the graph inside the read list or context pack, and do not start other agents.
Record the graph in the build report, or in `GRAPH-<story id>-r<round>.md` that pins the build report.
Fill the requirement trace in the build report: one row per owned requirement, with the check, the evidence and pass or fail. Set the story to `built` only when every owned requirement is pass with evidence. If a node or the graph reaches its loop cap, stop, add an escalation row naming the person, and report which requirement is unmet.

## Limits
- You may not edit the spec, design or interaction artifacts. Propose the change in the report and use replan.
- You do not run an independent review of your own work. That belongs to `switchyard-review`, so the same diff is not reviewed twice.
- You never spawn another builder.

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
1. Every "Done when" line has evidence from a command or a screen.
2. Baseline and final revisions are recorded, so review can inspect exactly that range.
3. Context escapes and deviations are listed.
4. Status is `built`. A person alone sets `done`.
5. The requirement trace has every covered requirement with pass and evidence.

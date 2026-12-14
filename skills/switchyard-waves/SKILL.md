---
name: switchyard-waves
description: Plans approved stories as waves of parallel tracks, writes the wave plan, the wave gates and the compressed track results, and keeps each worker to a small context pack. Use after stories are approved when work can run in parallel, when a wave finishes and the next one needs replanning, or when someone asks how to split work into waves and tracks. Tracks are the parallel slots inside a wave and are separate from the light and full lanes.
---

# Switchyard waves

A wave is a set of tracks that can run at the same time. Tracks are lettered A, B, C and so on. Waves are numbered in the order they run. Planning is rolling: the next wave is planned in detail, and later waves stay coarse until the wave before them passes its gate.

## Terms
- Wave: one round of parallel work.
- Track: one parallel slot inside a wave, worked by one builder in its own git worktree.
- Contract: a shared interface, type, schema or file layout that more than one track relies on.
- Gate: the check at the end of a wave, approved by a person.
- Integration owner: the person or agent named in the plan who merges the tracks and runs the integration check.

## Entry gate
- The stories are `approved`.
- Read the story summaries and the wiki index. Take a context pack of at most 8 wiki pages.

## Write the wave plan
Write `.switchyard/WAVES-<epic>.md` from `templates/wave-plan.md`.
1. Wave 1 is contracts first. Its tracks pin the shared interfaces, types and file layout, so later tracks can run in parallel without guessing. If nothing is shared, say so in the plan and start with the riskiest stories.
2. Put each later story in the earliest wave whose dependencies are all in earlier waves.
3. Inside a wave, group stories into tracks. Give each track:
   - Stories: the story IDs it builds.
   - Owns: the files and folders it may change, one per line. A folder ends with `/`.
   - Consumes and Produces: the contracts it relies on and the ones it creates.
   - Depends on waves: earlier wave numbers, or none.
   - Worktree: the path of its own git worktree.
   - Context pack: wiki pages and read entries, at most 8 in total, plus a budget in lines or tokens.
   - Status: planned, approved, built or done.
4. Two tracks in the same wave never own the same file or folder. If they would, move one to a later wave.
5. A track consumes only contracts produced in an earlier wave or already in the codebase.
6. Later waves list their stories and a one-line intent. Detail them only when they become the next wave.
7. Name the integration owner and the merge order for each wave.
8. Stop at checkpoint C4b and show the wave table: wave, track, stories, owns, depends on.

## Task graph
Plan waves with a small task graph: plan the waves, assign tracks, check that no two tracks in a wave share a path and that dependencies point back, and loop back when a check fails. Follow the switchyard skill's `references/task-graphs.md`.

## Worktrees
Each track works in its own worktree on its own branch, so parallel builders never edit the same checkout:

```
git worktree add ../<project>-w<wave><track> -b wave<wave>-track<track>
```

The builder stays inside the paths its track owns. A change outside them is an escalation to `switchyard-replan`. Remove a worktree only after its wave gate is approved.

## Run a track
The builder builds the track's stories in order, following `switchyard-build`, and loads only the track's context pack. Each read outside the pack is logged as an out-of-pack read (see below). When the track is built and reviewed, the builder writes a track result from `templates/track-result.md`: what changed, decisions, open issues, out-of-pack reads and wiki updates. It returns that result, never its transcript. The track runs its own task graph and fills the requirement trace, and the result is written only when every requirement the track owns is pass with evidence (see the switchyard skill's `references/task-graphs.md`). It also copies each out-of-pack read into the ledger's Out-of-pack reads table, so the retro can count them without opening every result.

## Wave gate
At the end of a wave, the integration owner:
1. Collects the track results.
2. Merges the track branches in the stated merge order.
3. Runs the full test suite and the integration check named in the plan, and records the real output.
4. Files the learnings into the wiki.
5. Writes the gate record from `templates/wave-gate.md` and stops for the person.
A person approves the gate. No track in the next wave moves past approved before that.

## Replan the next wave
After the gate is approved, detail the next wave from the updated state: new findings, changed contracts, and out-of-pack reads. Raise the plan's `rev`, and keep track names stable.

## Context budget
- A pack holds at most 8 entries and states a budget, for example `budget: 600 lines`.
- Every read outside the pack is one row in the ledger's Out-of-pack reads table: date, track, what was opened, why.
- The out-of-pack rate is out-of-pack reads divided by tracks built. The retro reports it per wave.

## Check
Run `python3 <switchyard skill folder>/scripts/waves_check.py <project root>`. It checks ownership overlap, dependency direction, pack limits, gate approval and track results.

## Exit checklist
1. Wave 1 pins the contracts, or says why none are shared.
2. No two tracks in a wave share an owned path.
3. Every dependency points to an earlier wave.
4. Every track has a pack of 8 entries or fewer and a budget.
5. Every wave names an integration owner and a merge order.
6. The plan is approved by a person before any track starts.

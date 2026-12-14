---
name: switchyard-review
description: Independently reviews a built story or change card against its requirements, runs the checks, and returns a verdict that routes the work forward or back to the earliest layer where the problem started. Use after a build report exists, when the user says review this, or when a second review round is due. The reviewer and QA role of Switchyard, and the source of its loop back.
---

# Switchyard review (reviewer)

The reviewer works from the written basis and the diff, not from the builder's reasoning. Review runs once per diff range. A later round runs every covered check again, because a fix can break a check that passed, and applies the defect and risk lenses only to the new range.

## Entry gate
- A build report with status `built` and a revision range exists.
- Load the basis: the story and the requirement and check IDs it covers, or the change card. Load the diff for the range. Do not load the builder's chat.
- Skip the defect and risk lenses for any range already listed in the review history for this story. Conformance always covers every check.

## Depth
- quick (default for the light lane): conformance and a test run.
- full (default for the full lane): conformance, defects, and risk.

## Steps
1. Conformance. For each covered check, run it or inspect the artifact, and record evidence. Judged requirements go to the person with a request to look, not a verdict.
2. Defects (full only). Look for edge cases, error paths, state that does not survive failure, and code the story did not need.
3. Risk (full only). Look for regressions in neighbouring behavior, missing tests for the stated test level, and anything the design said should be true but the diff does not show.
4. Fan out only if your tool supports helpers. One helper per lens, one level deep, each given the basis and the diff. Helpers do not spawn helpers. Otherwise run the lenses in sequence.
5. Label each finding with severity (blocker, major, minor) and its origin layer: the earliest artifact where the first wrong thing lives. Layers: code, story, design, interaction, spec, brief.
6. Pick one verdict from the table below. Write the report from `templates/review-report.md`.

## Verify the requirement trace
Before choosing a verdict, check the build report's requirement trace. Every requirement the story or change card covers must appear with pass and evidence you can open: a test name, a command with output, a file and line, or a screenshot. Rerun the checks where you can. A missing, failing or unsupported entry rules out `accept` and goes back as `fix`, naming the requirement ID.

## Verdicts
| Verdict | Meaning | Goes to |
|---|---|---|
| accept | Every check met, no blockers | The person, who may mark done |
| fix | Defects inside the story | `switchyard-build` with the finding list |
| reslice | The story is the wrong shape | `switchyard-slice` via `switchyard-replan` |
| redesign | A design or interaction decision failed | `switchyard-replan` to the design layer |
| respec | A requirement is missing, wrong or contradictory | `switchyard-replan` to the spec layer |
| rebrief | The intent is wrong | `switchyard-replan` to the brief layer |

## Loop budget
Count fix verdicts per story from the review reports, whose IDs end in `-r<round>`. After two `fix` rounds, the third goes to a person with a take-over checkpoint, because a third round usually means the cause sits upstream.

## Checkpoint (C5)
Show the verdict, blockers first, and the evidence table. The person marks `done` on accept, or confirms the routing on any other verdict.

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
1. Every covered check has evidence or is marked judged.
2. Every finding has severity and origin layer.
3. The reviewed range is recorded.
4. One verdict, with its destination.
5. Nothing was fixed by the reviewer. Findings go to the owner skill.

---
name: switchyard
description: Entry point for planned AI-assisted software work. Use when the user hands over a feature, change, bug or idea and the size of the job is unclear, when they ask what to do next on work already tracked in a .switchyard folder, or when they ask to start, resume, triage or check the status of a Switchyard workflow. Decides between the light lane and the full lane, keeps the ledger, and names the next skill.
---

# Switchyard

Switchyard is a graph of small skills that pass written artifacts to each other. This skill is the front door. It does three things: triage a request into a lane, keep the ledger, and name the next skill. It does not write briefs, specs or code itself.

## Before you start
1. Look for `.switchyard/ledger.md` in the project root. If it is missing, create it from `templates/ledger.md`.
2. If `.switchyard/context.md` is missing, offer `switchyard-context` once. A person can decline.
3. If `.switchyard/wiki/` is missing, offer to seed it with `switchyard-wiki`. A person can decline.
4. If `.switchyard/` itself is missing and the person is starting a project, offer `switchyard-project`.

## Triage a new request
Answer these six questions from the request and a quick look at the code. Write each answer in one line.
1. Can the goal be stated in one sentence without the word "and"?
2. Does it leave every external contract alone (API, data schema, permissions, billing, legal copy)?
3. Can one reverted commit undo it?
4. Could a person write the acceptance check today, with no open product question?
5. Does it fit one build session (about 300 changed lines, a handful of files, tests excluded)?
6. Does it avoid a new user-visible state or flow?

All six yes: light lane. Any no: full lane. Money, safety, regulated or contracted work goes full regardless. Record the answers and the lane in the ledger, then show them to the person. They can override the lane. Record an override with their name.

## Lanes
- Light: `switchyard-change-card`, `switchyard-build`, `switchyard-review` (quick depth), the person marks done.
- Full: `switchyard-brief`, `switchyard-spec`, `switchyard-architecture`, `switchyard-interaction` (only when the UI changes), `switchyard-slice`, optionally `switchyard-waves` to group stories into waves and tracks, then for each story `switchyard-build` and `switchyard-review`, with a wave gate after each wave, then `switchyard-retro`.
- Any lane can be interrupted by `switchyard-replan` when review or new information invalidates earlier work.

## Resume existing work
Read the ledger and name the first match from this list. Say why in one line.
1. An artifact with status `stale`: its owner skill revalidates it.
2. An artifact `awaiting-approval`: remind the person, and do nothing else on that branch.
3. A story `approved` and unblocked: `switchyard-build`.
4. A story `built` with no review: `switchyard-review`.
5. A story with an accept verdict awaiting the person's `done`.
6. Every story done in an epic: `switchyard-retro`.

## Rules for every Switchyard skill
- Artifacts live in `.switchyard/` and carry the frontmatter in `templates/artifact-header.md`. Only a person sets `approved` or `done`.
- Every status change gets a row in the ledger's Status history: date, artifact, from, to, and who made it (the skill name or the person's name). A person who takes over after two fix rounds gets a row with `takeover` in the To column.
- Entry gate: before working, read the upstream artifact's "Summary for downstream" and run its exit checklist. If it fails, stop, list the gaps by checklist number, and route back. Do not guess around a gap.
- Handoff block: every artifact ends with decisions made in conversation, options rejected and why, open questions, and tagged assumptions. The next skill reads it first, because conversation context does not survive the handoff on its own.
- Revision mode: every owner skill can revise its artifact in place when replan routes to it. IDs never change, and removed items keep their ID marked removed.
- No self-delegation. A skill may fan out to helper agents one level deep, and only `switchyard-review` does so by default. A helper never starts another helper.
- When a step needs a human judgment, ask one specific question with a recommended answer. Skip questions the repository can answer.
- Wiki: when the wiki exists, read its index before creating an artifact or page, so work already done is not repeated. After a phase finishes, file the artifact into the wiki with the wiki skill. When an agent or a fresh session starts a phase, give it a context pack of at most 8 wiki pages.
- Task graphs: every role lays out a small task graph inside its own context, checks its output against the requirement IDs it owns, and loops back on failure within a loop cap. Nothing is built, accepted or done until every owned requirement has a passing check with evidence. See `references/task-graphs.md`.
- Team: when the Switchyard agents are installed, delegate each phase to the matching agent (analyst, product, architect, interaction designer, planner, builder, reviewer). Delegation is one level deep. Otherwise run each skill in this session. Checkpoints always come back to the person.

## Check the ledger
Before you finish, run the ledger check from the project root. The path is relative to the repository that holds the skills. From an installed copy, use the switchyard skill folder:

```
python3 skills/switchyard/scripts/ledger_check.py .
```

It reports illegal status changes, approvals not made by a person, stale pins, missing handoff blocks, long read lists, fix rounds past the limit of two, and lane overrides without a name. Fix every ERROR that your step caused, or report it to the person if only they can fix it, for example by approving. Warnings are for the person to judge.

## Exit
Run the ledger check above. The ledger shows the lane, the triage answers, and the next skill. Report them in three lines.

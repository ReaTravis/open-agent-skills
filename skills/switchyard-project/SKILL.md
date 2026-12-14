---
name: switchyard-project
description: Sets up a project to be worked through with Switchyard, as a reusable starting template for job projects and side projects alike. Use when someone starts a new project or joins an existing one and wants a working structure, when they ask to scaffold .switchyard, or when they ask how to run a project with the Switchyard team. Creates the ledger, the context file and a wiki seed, asks a few kickoff questions, and lays out the working rhythm.
---

# Switchyard project kickoff

A template for working through a project. It sets up the files once, asks only what the files cannot answer, and then hands each piece of work to the Switchyard front door.

## 1. Scaffold
Create `.switchyard/` if it is missing. Never overwrite a file that already exists.
- `ledger.md` from the switchyard skill's `templates/ledger.md`.
- `context.md` from the switchyard-context skill's `templates/context.md`, filled in by that skill.
- `wiki/` from the switchyard-wiki skill's `templates/`: `index.md`, `log.md`, `SCHEMA.md`.
- `wiki/pages/overview.md` from `templates/overview.md` in this skill.
- `project.md` from `templates/project.md` in this skill.

## 2. Kickoff questions
Ask at most five, each with a suggested answer drawn from the repository when you can find one. Skip any the repository already answers.
1. What is this project for, and who uses the result?
2. What does done look like for the next milestone?
3. What must not break?
4. Who approves checkpoints? One name is enough.
5. Are there constraints that force the full lane, such as money, safety, regulation or a contract?

Write the answers into `project.md` and the overview page. Mark anything unanswered as [confirm: person].

## 3. Working rhythm
For each piece of work:
1. **Triage.** The switchyard front door asks its six questions and picks the light or full lane.
2. **Plan in the lane.** Light: a change card. Full: brief, spec, design, interaction when the UI changes, stories.
3. **Checkpoints.** Stop at each one. The named approver approves, steers, overrides or takes over. Only a person approves or marks done.
4. **Plan waves when work can run in parallel.** Group the approved stories into waves of parallel tracks with switchyard-waves. Wave 1 pins the shared contracts. Each track owns its own files, works in its own git worktree and loads only its context pack.
5. **Work in a task graph.** Each role lays out a small graph inside its context: plan, do, check against the requirement IDs it owns, and loop back on failure, within loop caps. Nothing is called built, accepted or done until every owned requirement has a passing check with evidence in the requirement trace.
6. **Build and review.** One story or card per build session. Review returns a verdict and routes work back when needed. A track returns a short track result, never its transcript.
7. **Wave gate.** The integration owner merges the tracks in the stated order, runs the tests and the integration check, and files the learnings into the wiki. A person approves the gate, then the next wave is planned from the updated state.
8. **Wiki upkeep.** After each phase, file the artifact into the wiki. Before starting a phase, read the index and take a context pack.
9. **Verify.** Run the ledger check, which also checks the wiki.
10. **Retro.** When an epic or milestone ends, run the retro and consider the improvement proposals in the self-improvement notes.

## 4. Team
If the agent team is installed, the front door delegates each phase to the matching agent. If not, the same session follows each skill in turn. The agents and their install steps are in the switchyard skill's `agents/README.md`.

## Exit
Report what was created, the kickoff answers, and the first suggested step.

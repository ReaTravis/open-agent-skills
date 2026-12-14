# Switchyard agent team

Seven agents, one per role. Each one loads its Switchyard skill, reads a small context pack from the wiki, writes only what its role owns, and stops at its checkpoint. The coordinator is the main session running the switchyard front-door skill. It is not a separate agent, because a coordinator subagent would add a layer of delegation and every role it starts would sit two levels down.

| Agent | Skill | Writes |
|---|---|---|
| switchyard-analyst | switchyard-brief | brief, ledger, wiki |
| switchyard-product | switchyard-spec | spec, ledger, wiki |
| switchyard-architect | switchyard-architecture | design, ledger, wiki |
| switchyard-interaction-designer | switchyard-interaction | interaction, ledger, wiki |
| switchyard-planner | switchyard-slice, switchyard-waves | stories, wave plan, ledger, wiki |
| switchyard-builder | switchyard-build | code, tests, build report, track result, ledger |
| switchyard-reviewer | switchyard-review | review report, ledger |

## Waves, tracks and integration
When work runs in waves, each track is built by one builder in its own git worktree, with only that track's context pack. The builder returns a short track result.

The integration owner is named in the wave plan for each wave. By default it is the person who approves the checkpoints. That person may name the main session, which coordinates the team, to do the merging and checks, but the gate approval stays with a person. Integration is where bugs hide when parallel tracks come back together, so it always has one named owner. It is not a separate agent.

## Task graphs
Each agent lays out a small task graph inside its own context pack: plan, do, check against the requirement IDs or acceptance checks it owns, and loop back on failure. Nodes have exit conditions and loop caps. When a cap is hit, the agent escalates to a person. Nothing is built, accepted or done until every owned requirement has a passing check with evidence in the requirement trace. The builder writes the trace, the reviewer verifies it, and a person still sets done. The format is in the switchyard skill's `references/task-graphs.md`.

## Least privilege
- Claude Code: each file lists its tools in `tools`. No agent except the reviewer gets the `Agent` tool, and the reviewer may use it only for helper reviewers one level deep. The planner and reviewer have no instruction to edit source code, and their files say so. Claude Code's tool list cannot limit writes to one folder, so that part is a written rule, not an enforced one. Only the builder edits source code.
- Cursor: subagent files have no tool list. The only switch is `readonly`, and it blocks all file edits, including the artifacts these agents must write. So every Cursor agent is `readonly: false`, and the limits live in the instructions.

## Install
Install the skills first (see the workflow overview). Then copy the agent files.

```
# Claude Code, for one project
mkdir -p .claude/agents
cp skills/switchyard/agents/claude/*.md .claude/agents/

# Cursor, for one project
mkdir -p .cursor/agents
cp skills/switchyard/agents/cursor/*.md .cursor/agents/
```

Cursor also reads `.claude/agents/` for compatibility. Keep one copy per project so the same agent is not defined twice.

## Run
Ask the main session, for example: "use switchyard to add saved views to the orders table". The front door triages the request, then delegates each phase to the matching agent. Each agent returns at its checkpoint, and the main session shows the checkpoint to the person. The person approves, steers, overrides or takes over.

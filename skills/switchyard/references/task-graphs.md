# Task graphs and requirement traces

Every Switchyard role works inside the context it was given: its context pack, its story's read list, or its track's pack. Inside that context, the role lays out its own small task graph, runs it, and checks its output against the exact requirements it owns. Work is not built, accepted or done until those requirements have passing checks with evidence.

## The graph
A task graph is a `## Task graph` section in the artifact the role writes, such as a build report, review report, story or track result. When that artifact should stay short, write it as a separate `GRAPH-<id>.md` file with `type: graph` that pins the artifact in `upstream`.

The graph has four kinds of node:
- **plan**: decide the steps, and tie each step to a requirement ID or acceptance check.
- **do**: carry out the steps.
- **check**: run the checks for the owned requirement IDs and record evidence.
- **end**: the exit. Reached only when every owned requirement passes with evidence.

A failed check loops back to do, or to plan when the plan itself was wrong. The graph stays small, usually four to six nodes. It never reaches outside the context pack for its requirements. If a requirement it needs is not in the pack, that is an out-of-pack read or an escalation, not a reason to widen the graph.

## Format
```
## Task graph
Graph loop cap: 4

| Node | Kind | Exit condition | Covers | Max iterations | Iterations | Next |
|---|---|---|---|---|---|---|
| plan | plan | tasks listed, each tied to a covered requirement | none | 1 | 1 | do |
| do | do | the change is written and the narrow tests run | R-01/a | 3 | 1 | check |
| check | check | every covered requirement passes with evidence | R-01/a | 3 | 2 | done, do |
| done | end | the requirement trace shows pass with evidence for every covered requirement | R-01/a | 1 | 1 | none |
```

Every node states its exit condition. Next lists the nodes that may follow, separated by commas. Use `none` for the end node.

## Loop caps
- Each node has Max iterations. The default is 3 for do and check, and 1 for plan and end.
- Each graph has a Graph loop cap, the total iterations across all nodes. The default is 6.
- Iterations records how many times each node actually ran.
- When a node or the graph reaches its cap without passing, stop. Add an escalation row to the ledger's Status history: `<date> | <artifact> | <status> | escalation | <person>`. Report what failed and which requirement is unmet. A person decides what happens next.
- This matches the fix-round rule: after two fix verdicts, a person takes over. A graph cap never buys more rounds than that rule allows.

## Requirement trace
Build reports and track results carry a `## Requirement trace` table:

```
## Requirement trace
| Requirement | Check | Evidence | Result |
|---|---|---|---|
| R-01/a | npm test -- save-view | src/views/save/save.test.ts:42, 3 passed | pass |
```

- Requirement: an ID from the spec (R-01, R-01/a, C-01) or a change card check (CHG/a).
- Check: the test, command or inspection that verifies it.
- Evidence: a test name, command with an output excerpt, file and line, or screenshot path. Never a claim without something a reviewer can open.
- Result: pass or fail.

A story owns the IDs in its Covers section. A change card owns its CHG checks. A track owns the Covers of its stories.

## Done means requirements met
- The builder sets a story or change card to built only when every owned requirement is in the trace with pass and evidence.
- A track result is written only when every requirement the track owns is in its trace with pass and evidence.
- The reviewer checks the trace against the evidence and does not give accept when an entry is missing, failing or without evidence.
- A person still sets done, and only when the trace passes and review accepted.
- A failing or missing trace entry blocks built, accept and done.

## Delegation
A task graph runs inside the agent that owns it. It does not start other agents. Delegation stays one level deep, and only the reviewer starts helpers.

## Check
`python3 <switchyard skill folder>/scripts/graph_check.py <project root>` checks exit conditions, caps, escalations, orphans, trace coverage and trace IDs. The ledger check runs it too.

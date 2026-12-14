# Switchyard

A workflow of small skills for planned AI-assisted software work. Each skill owns one role, reads one written artifact, writes the next one, and stops at a human checkpoint where a person can steer, check, override or take over. Review can send work back to the earliest layer that was wrong. A light lane handles small changes and a full lane handles large ones.

Everything is plain Markdown in the Agent Skills format, so Claude Code, Cursor and other agents that load SKILL.md files can use it.

## The graph

```mermaid
flowchart TD
  R["Request"] --> T{"switchyard triage<br/>six questions"}
  T -->|"all six yes"| CC["change card"]
  CC --> HL(["person approves card"])
  HL --> BU

  T -->|"any no"| BR

  subgraph Full["Full lane planning"]
    direction TB
    BR["brief"] --> H1(["person approves brief"])
    H1 --> SP["spec"]
    SP --> H2(["person approves spec"])
    H2 --> AR["architecture"]
    H2 --> UX["interaction<br/>UI changes only"]
    AR <-->|"reconcile"| UX
    AR --> H3(["person approves design"])
    UX --> H3
    H3 --> SL["slice"]
    SL --> H4(["person approves queue"])
  end

  H4 --> WV["waves<br/>group stories into tracks"]
  WV --> H4B(["person approves wave plan"])
  H4B --> BU["build one story or card<br/>in its track's worktree"]
  BU --> TG["task graph inside the builder<br/>plan, do, check, loop back<br/>capped, then escalate"]
  TG -->|"every owned requirement<br/>passes with evidence"| BUOK["story built"]
  BUOK --> RV["review<br/>quick or full"]
  TG -->|"loop cap hit"| ESC(["person takes the escalation"])
  RV --> VT{"trace verified<br/>against evidence"}
  VT -->|"missing, failing or<br/>no evidence"| BU
  VT -->|"passes"| V{"verdict"}
  V -->|"accept"| H5(["person marks done"])
  GT["wave gate<br/>integration owner merges,<br/>tests, files learnings"]
  H5 -->|"work in tracks:<br/>every track in the wave<br/>built and reviewed"| TR["track result<br/>compressed return"]
  TR --> GT
  GT --> HG(["person approves gate"])
  HG -->|"replan next wave"| WV
  H5 -->|"epic complete"| RT["retro"]
  RT --> CX["context.md updated"]
  V -->|"fix, 2 rounds at most"| BU
  V -->|"reslice, redesign,<br/>respec, rebrief"| RP["replan"]
  BU -->|"escalation trigger"| RP
  RP -->|"origin layer and everything<br/>below it goes stale"| Full
```

Rounded boxes are human checkpoints. Nothing moves past one until a person sets the artifact to approved. A change card that outgrows the light lane goes through replan into the full lane.

## Skills

| Skill | Role | Writes |
|---|---|---|
| [switchyard](../SKILL.md) | Front door: triage, ledger, next step | ledger |
| [switchyard-context](../../switchyard-context) | Keeps one short repository context file | context |
| [switchyard-brief](../../switchyard-brief) | Analyst: fixes the intent | brief |
| [switchyard-spec](../../switchyard-spec) | Product: numbered requirements and checks | spec |
| [switchyard-architecture](../../switchyard-architecture) | Architect: decision records, interfaces, test levels | design |
| [switchyard-interaction](../../switchyard-interaction) | Interaction designer: states, flows, copy | interaction |
| [switchyard-slice](../../switchyard-slice) | Planner: stories with short read lists | stories |
| [switchyard-waves](../../switchyard-waves) | Planner: groups approved stories into waves and parallel tracks, each with its own files and context pack, and runs the wave gates | wave plan, gate records |
| [switchyard-change-card](../../switchyard-change-card) | Light lane: half-page change card | change card |
| [switchyard-build](../../switchyard-build) | Builder: one story per fresh session | build report |
| [switchyard-review](../../switchyard-review) | Reviewer: verdict and routing | review report |
| [switchyard-replan](../../switchyard-replan) | Goes back to the right layer | replan note |
| [switchyard-retro](../../switchyard-retro) | Closes an epic and edits the context | retro |
| [switchyard-wiki](../../switchyard-wiki) | Keeps a small wiki of linked pages with an index and a log, files artifacts after each phase, and gives each agent a context pack | wiki pages |
| [switchyard-project](../../switchyard-project) | Kickoff template. Scaffolds the project folder and lays out the working rhythm for any project | ledger, context, wiki seed |

## Light lane or full lane

The front door asks six questions. All six yes means light.

1. Can the goal be said in one sentence without "and"?
2. Does it leave every external contract alone (API, data schema, permissions, billing, legal copy)?
3. Can one reverted commit undo it?
4. Could a person write the acceptance check today?
5. Does it fit one build session, about 300 changed lines?
6. Does it avoid a new user-visible state or flow?

Money, safety, regulated and contracted work goes full regardless. You can override the lane at any time, and the ledger records who did.

A light change that touches more than two files beyond its card, needs a contract change, grows a new state, hits an unanswered product question, or fails review twice moves to the full lane through replan. The card becomes the seed of the brief, so the thinking already done is kept.

## What a person controls

Every checkpoint offers four moves.

- Approve: you set the artifact to approved. No skill does this for you, and only you mark a story done.
- Steer: you comment, the skill revises, and the checkpoint reopens.
- Override: you state the decision. It is recorded with your name and the work continues from it.
- Take over: you edit the artifact or do the step yourself. The next skill checks your version before it continues.

## Design choices

- **Artifacts carry the memory.** Each one pins the revision of its upstream, opens with a short summary for the next skill, and ends with a handoff block holding decisions made in conversation, rejected options and tagged assumptions.
- **Entry gates fail fast.** A skill checks the upstream exit checklist before it starts and reports gaps by number.
- **Read lists keep sessions small.** Each story names at most eight things to read. Opening anything else is logged as a context escape.
- **One independent review per diff.** The builder verifies its own work with real command output. The reviewer inspects the diff range once, and later rounds rerun every covered check and apply the defect and risk lenses only to new ranges.
- **Loops have a budget.** Two fix rounds, then a person takes over. Replans that reach the brief or spec need a checkpoint.
- **A wiki holds the memory in small pieces.** Short linked pages with an index and a log let each agent read a few pages instead of whole documents. Story read lists can name wiki pages.
- **Waves and tracks keep parallel work small.** A wave is one round of work, and its tracks are the parts that run side by side. Tracks are not the light and full lanes. Wave 1 pins the shared contracts. Two tracks in one wave never own the same files, and each works in its own git worktree. Each track gets a context pack of at most eight entries with a budget, and returns a short track result instead of its transcript. At the end of a wave the integration owner merges the tracks in a stated order, runs the tests and the integration check, and files what was learned into the wiki. A person approves the gate before the next wave builds, and the next wave is then planned from the updated state.
- **Task graphs inside each context.** Each role lays out a small graph in its own context pack: plan, do, check against the requirement IDs it owns, and loop back on failure. Every node has an exit condition and a loop cap, and a graph that hits its cap escalates to a person. Built, accept and done all need a requirement trace where every owned requirement is pass with evidence. The format and caps are in [task-graphs.md](task-graphs.md).
- **Stale propagates down.** When an upstream artifact changes, everything pinned to the old revision is marked stale and revalidated by diff.

## Install

Copy every switchyard skill folder together. They route between each other, so a partial install will stall.

```
# Claude Code, for one project
cp -r skills/switchyard* .claude/skills/

# Claude Code, for every project
cp -r skills/switchyard* ~/.claude/skills/

# Cursor, for one project
cp -r skills/switchyard* .cursor/skills/
```

Paths differ between agents and versions, so check your agent's documentation if the skills do not show up. Then ask for "switchyard" with a request, for example "use switchyard to add saved views to the orders table". Artifacts are written to `.switchyard/` in your project. Commit that folder if you want the history.

## Check the ledger

`scripts/ledger_check.py` in the switchyard skill folder checks a project's `.switchyard/` folder. It uses only the Python standard library.

```
python3 skills/switchyard/scripts/ledger_check.py path/to/project
```

It exits with 0 when there are no errors, 1 when there are, and 2 when the project has no `.switchyard/` folder or ledger. Warnings do not fail the run unless you add `--strict`. Each message names the file and line.

It checks that:
- artifact frontmatter is complete, and each ID is unique and matches its file name;
- every status change in the ledger's Status history is legal and ends at the artifact's current status;
- only a person sets approved or done, with `approved_by` and `approved_on` filled in;
- each pinned upstream revision matches, and a mismatch is reported as stale;
- staleness spreads to downstream planning artifacts;
- every artifact has a summary for downstream and a handoff block at the end;
- each story's read list has at most 8 entries;
- no story goes to a third build round after two fix verdicts unless a person recorded a takeover;
- every lane override names the person who made it;
- the ledger's artifact table agrees with the files.

The ledger needs a Status history table for these checks. Its template is `templates/ledger.md`. Two example projects sit in `examples/ledger-check/`, one that passes and one that fails. To run the tests:

```
python3 skills/switchyard/scripts/test_ledger_check.py
```

## Agent team

Seven agents, one per role, live in the agents folder, with a Claude Code set and a Cursor set. The main session running the front door coordinates them. See [agents/README.md](../agents/README.md) for tools, limits and install steps.

## Project kickoff

[switchyard-project](../../switchyard-project) sets up the project folder with a ledger, context and wiki seed, asks up to five kickoff questions, and lays out the working rhythm.

## Wiki checks

The wiki checker in the scripts folder checks the wiki: the index matches the pages, links resolve, pages stay within 60 lines, pages citing stale or outdated artifacts are marked stale, and it warns about orphan and duplicate pages. The ledger check runs it too when a wiki exists, and checks that every wiki page named in a read list exists. Run the wiki tests with:

```
python3 skills/switchyard/scripts/test_wiki_check.py
```

## Self-improvement

[self-improvement.md](self-improvement.md) describes how the workflow and each agent improve from evidence, and what a person approves.

## Credit

Switchyard borrows its structure from the [BMad Method](https://github.com/bmad-code-org/BMAD-METHOD): role-based skills that hand written artifacts to each other, a fast route for small changes and a deeper route for large ones, and builds that stop short of done. Every word here is original, and none of BMad's text or code is included. If you want the original, use it.

The wiki follows the LLM wiki idea described by Andrej Karpathy in [LLM Knowledge Bases](https://x.com/karpathy/status/2039805659525644595) (April 2, 2026) and the [LLM Wiki gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) (April 4, 2026): an LLM compiles sources into a maintained Markdown wiki with an index and a log, and lints it.

Switchyard is independent. It is not affiliated with or endorsed by BMad Code, LLC. BMad and BMad Method are trademarks of BMad Code, LLC.

## License

MIT. See the repository license.

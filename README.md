# Open agent skills

A small set of original skills in the Agent Skills format: one folder per skill, each with a SKILL.md that Claude Code, Cursor and other agents can load. They cover reviewing agent interfaces for hidden states, turning design tokens into diagrams, screening drafts before they go out, improving a skill with evidence, tailoring a resume without inventing anything, editing prose so it sounds written by a person, and running planned software work as a graph of skills with human checkpoints. A few prompt packs sit alongside for people who want the ideas without installing anything.

Everything here is written from scratch and released under the MIT license.

## Install

Copy the skill folder you want into your agent's skills directory.

```
# Claude Code, for one project
cp -r skills/agent-state-review .claude/skills/

# Claude Code, for every project
cp -r skills/agent-state-review ~/.claude/skills/

# Cursor, for one project
cp -r skills/agent-state-review .cursor/skills/
```

Paths differ between agents and versions, so check your agent's documentation if a skill does not show up. Each skill loads when its description matches the task, or you can ask for it by name.

## Skills

| Skill | What it does |
|---|---|
| [agent-state-review](skills/agent-state-review) | Reviews a UI, spec or flow for an AI agent and checks that every state (queued, working, waiting on a human, blocked, stuck, done, failed, handed off) is designed and visible. Returns findings ranked by severity. |
| [tokens-to-diagram](skills/tokens-to-diagram) | Turns CSS or JSON design tokens into flow, state and loop diagrams as SVG, with a Pillow PNG fallback, a layout rule set and a self-critique pass. Includes a runnable script. |
| [post-draft-screener](skills/post-draft-screener) | Screens a social or blog draft for political or adult content, flagged tags and links, unverifiable claims and missing credit. Returns pass, rewrite or drop with reasons. |
| [skill-improvement-loop](skills/skill-improvement-loop) | Improves a skill or prompt by proposing edits, probing each on the same tasks, composing the winners and keeping a lessons file. |
| [resume-tailor](skills/resume-tailor) | Tailors a resume to a posting using only facts you supplied, flags gaps as questions and logs every change. |
| [human-prose-edit](skills/human-prose-edit) | Edits a draft for specificity, rhythm and a clear point, and asks you for details instead of inventing them. |

## Switchyard workflow

[Switchyard](skills/switchyard/references/workflow.md) is a set of skills that work as one graph. Install every switchyard skill folder together, because they route between each other.

| Skill | What it does |
|---|---|
| [switchyard](skills/switchyard) | Front door. Sorts a request into the light lane or the full lane, keeps the ledger, and names the next skill. |
| [switchyard-context](skills/switchyard-context) | Keeps one short project context file with commands, conventions and hard rules. |
| [switchyard-brief](skills/switchyard-brief) | Analyst. Turns a rough idea into a one-page brief with intent, what must not change, and out of scope. |
| [switchyard-spec](skills/switchyard-spec) | Product. Writes numbered, testable requirements with acceptance checks. |
| [switchyard-architecture](skills/switchyard-architecture) | Architect. Records technical decisions, interfaces and test levels. |
| [switchyard-interaction](skills/switchyard-interaction) | Interaction designer. Designs states, flows and copy, including failure and recovery. |
| [switchyard-slice](skills/switchyard-slice) | Planner. Breaks the work into ordered stories, each with a read list of at most eight entries. |
| [switchyard-waves](skills/switchyard-waves) | Groups approved stories into waves of parallel tracks, each with its own files, worktree and small context pack, and runs the wave gates that a person approves. |
| [switchyard-change-card](skills/switchyard-change-card) | Light lane. Writes a half-page change card for a small change. |
| [switchyard-build](skills/switchyard-build) | Builder. Implements one story or change card and stops at built. |
| [switchyard-review](skills/switchyard-review) | Reviewer. Returns a verdict that sends work forward or back to the layer where the problem started. |
| [switchyard-replan](skills/switchyard-replan) | Routes work back to the earliest layer that is wrong and marks downstream artifacts stale. |
| [switchyard-retro](skills/switchyard-retro) | Closes a finished epic and proposes edits to the project context. |
| [switchyard-wiki](skills/switchyard-wiki) | Keeps a small wiki of linked pages with an index and a log, files artifacts after each phase, and gives each agent a context pack of only the pages it needs. |
| [switchyard-project](skills/switchyard-project) | Kickoff template for working through any project with Switchyard. Scaffolds the project folder with a ledger, context and wiki seed. |

To copy every Switchyard skill into Claude Code for one project:

```
cp -r skills/switchyard* .claude/skills/
```

## Prompt packs

| File | Use |
|---|---|
| [prompts/resume-tailoring.md](prompts/resume-tailoring.md) | Six prompts for tailoring, gap finding, bullet rewrites and interview prep |
| [prompts/human-writing.md](prompts/human-writing.md) | Five prompts for editing generic drafts |
| [prompts/ui-design-critique.md](prompts/ui-design-critique.md) | Six prompts for critiquing screens and flows |

## Checking the skills

Run the checker from the repository root.

```
python3 scripts/check_skills.py
```

It confirms each SKILL.md has frontmatter with a name that matches its folder and a description of the right length, and it flags em and en dashes in the Markdown files. To see the diagram skill work, run its example:

```
python3 skills/tokens-to-diagram/scripts/render_diagram.py --tokens skills/tokens-to-diagram/examples/tokens.css --out out/
```

It needs Python 3 and Pillow.

To check a Switchyard project's ledger and artifacts, run this from the repository root, with the path of the project that holds `.switchyard/`:

```
python3 skills/switchyard/scripts/ledger_check.py path/to/project
python3 skills/switchyard/scripts/test_ledger_check.py
```

The first command exits with 1 when it finds an error and names the file and line. The second runs its tests against the example projects in `skills/switchyard/examples/ledger-check/`. Both need only Python 3.

To check a project's wiki on its own:

```
python3 skills/switchyard/scripts/wiki_check.py path/to/project
python3 skills/switchyard/scripts/test_wiki_check.py
```

To check a project's wave plan on its own, for ownership overlap inside a wave, dependencies that point forward, pack limits, gate approvals and missing track results:

```
python3 skills/switchyard/scripts/waves_check.py path/to/project
python3 skills/switchyard/scripts/test_waves_check.py
```

The ledger check also runs the wave check when a wave plan exists.

To check task graphs and requirement traces on their own, for missing exit conditions, loop caps hit without an escalation, orphan nodes, and requirements that are missing, failing or without evidence in a trace:

```
python3 skills/switchyard/scripts/graph_check.py path/to/project
python3 skills/switchyard/scripts/test_graph_check.py
```

The ledger check always runs the graph check. How each role lays out its task graph, and why built, accept and done need a passing trace, is in [task-graphs.md](skills/switchyard/references/task-graphs.md).

The Switchyard agent team is in the agents folder under the switchyard skill, with install steps in its README. How the workflow and each agent improve over time is described in [self-improvement.md](skills/switchyard/references/self-improvement.md).

## How the skills get better

The skill-improvement-loop skill describes the method each skill in this repository is meant to be improved with. Run the skill on three to five real tasks, write down what a reviewer would flag, propose one edit per flaw, test each edit alone on the same tasks, keep the ones that fix their flaw without regressions, and record what the evidence showed in a lessons file. The loop is a plain-language version of ideas from Google Research's Harness² project, linked from the skill's references. Issues and pull requests that bring a failing real task are the most useful kind.

## License

MIT. See [LICENSE](LICENSE).

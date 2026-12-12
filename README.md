# Open agent skills

A small set of original skills in the Agent Skills format: one folder per skill, each with a SKILL.md that Claude Code, Cursor and other agents can load. They cover areas where people search for help and where I found few good options: reviewing agent interfaces for hidden states, turning design tokens into diagrams, screening drafts before they go out, improving a skill with evidence, tailoring a resume without inventing anything, and editing prose so it sounds written by a person. A few prompt packs sit alongside for people who want the ideas without installing anything.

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

## Prompt packs

| File | Use |
|---|---|
| [prompts/resume-tailoring.md](prompts/resume-tailoring.md) | Six prompts for tailoring, gap finding, bullet rewrites and interview prep |
| [prompts/human-writing.md](prompts/human-writing.md) | Five prompts for editing generic drafts |
| [prompts/ui-design-critique.md](prompts/ui-design-critique.md) | Six prompts for critiquing screens and flows |

## Why these

I looked at what people search for and star before writing anything. Google autocomplete for "claude skill for" and "ai prompt for" kept offering writing like a human, resume tailoring, UI and UX design and job search. GitHub's agent-skills topics are crowded with design taste and coding-workflow skills, and thin on anything about how a person oversees a long-running agent. The skills above go where the demand showed up and the supply looked light. The dated evidence is in [docs/demand-research.md](docs/demand-research.md).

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

## How the skills get better

The skill-improvement-loop skill describes the method each skill in this repository is meant to be improved with. Run the skill on three to five real tasks, write down what a reviewer would flag, propose one edit per flaw, test each edit alone on the same tasks, keep the ones that fix their flaw without regressions, and record what the evidence showed in a lessons file. The loop is a plain-language version of ideas from Google Research's Harness² project, linked from the skill's references. Issues and pull requests that bring a failing real task are the most useful kind.

## License

MIT. See [LICENSE](LICENSE).

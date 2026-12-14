---
name: switchyard-wiki
description: Keeps a small project wiki of interlinked Markdown pages with an index and a log, turns finished Switchyard artifacts into short pages, and hands each Switchyard agent a context pack of only the pages it needs. Use when a Switchyard phase finishes and its artifact should be filed, when an agent is about to start and needs context, when someone asks what has already been decided or done, or when the wiki needs a lint pass for stale, duplicate or orphan pages.
---

# Switchyard wiki

The wiki is the project's memory in small pieces. Artifacts stay the source of truth. Wiki pages summarize them, link back to them, and link to each other, so an agent starting work reads an index and a few short pages instead of every document.

The idea comes from Andrej Karpathy's LLM wiki, where an LLM compiles raw sources into a maintained Markdown wiki with an index and a log, and lints it for problems. The workflow overview links the source.

## Layout
```
.switchyard/wiki/
  index.md        one line per page, with a link, a one-line summary and sources
  log.md          append-only record of ingests, packs and lint passes
  SCHEMA.md       the page format and size limits
  pages/*.md      one topic per page
```
Templates are in `templates/`. If `.switchyard/wiki/` is missing, create it from them.

## Page rules
- One topic per page. A page is 60 lines or fewer, frontmatter included.
- Frontmatter: `id` (matches the file name), `title`, `sources` (artifact IDs with revisions, or file paths), `updated` (date), `status` (`current` or `stale`).
- Every page ends with a `## Links` section listing related pages, or says none.
- Use relative Markdown links. Never copy an artifact whole. State what was decided and point to the artifact for the rest.
- When a source artifact changes revision or goes stale, each page that cites it becomes `status: stale` until it is rewritten.

## Before creating anything
Read `index.md` first. If a page already covers the topic, update that page. Do not add a second page for the same thing, and do not redo work the log shows is done.

## Ingest after a phase
Run this when an artifact reaches `awaiting-approval`, `approved`, `built` or `done`, and after a replan.
1. Read `index.md` and `log.md`.
2. Read the artifact's summary for downstream and its handoff block. Open the body only for decisions worth keeping.
3. For each decision, topic or piece of finished work, update the matching page or create one. Keep it short and cite the artifact with its revision.
4. Add back-links. Each page you touched lists its related pages, and those pages link back when the relation matters to their readers.
5. Update `index.md` so every page has one line.
6. Append to `log.md`: `## [YYYY-MM-DD] ingest | <artifact id>@<rev>`, plus one line on what changed.
7. Run the check below.

What to file, by artifact:
- Brief: the intent, who is affected, what must not change.
- Spec: one page per group of related requirements, with their IDs.
- Design: one page per decision, with the choice, the cost and the rejected options.
- Interaction: one page per moment, with its states.
- Story, build, review: update the capability's page with what was built, what review found, and the origin layer of each finding.
- Replan: mark affected pages stale, then update them.
- Retro: file the patterns and the edits a person approved.

## Context pack for an agent
When an agent starts:
1. Read `index.md`.
2. Pick the pages that match the agent's role and task, using `templates/pack-guide.md`.
3. Write the pack as a list of at most 8 pages, each with one line on why it matters. Name a cited artifact only when its page is not enough.
4. If the index has nothing relevant, say so. Do not pad the pack.
5. Mark any stale page in the pack, so the agent checks the artifact.
6. Append to `log.md`: `## [YYYY-MM-DD] pack | <agent> | <pages>`.
The agent reads the pack's pages and follows a link only when a page points to something it needs.

## Lint
Run after every few ingests, at each retro, or when asked.
1. Run `wiki_check.py` from the switchyard skill folder for the mechanical checks: index matches pages, broken links, size limits, pages citing stale or outdated sources, and orphans.
2. Read the pages for what a script cannot see: two pages that disagree, a claim a newer artifact contradicts, a topic mentioned often with no page of its own.
3. Fix mechanical problems. Propose content fixes to the person when they would change a decision.
4. Append to `log.md`: `## [YYYY-MM-DD] lint | <n> issues, <n> fixed`.

## Limits
- The wiki never sets an artifact's status and never approves anything.
- If the wiki and an artifact disagree, the artifact wins. Fix the page.

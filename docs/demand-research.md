# Demand research

Collected December 11 and 12, 2026. Star counts are from the GitHub search API on those dates. Google autocomplete was read from the public suggestion endpoint on December 11, 2026 (United States, English). Search volume figures come from a dated third-party count, cited below.

## Google autocomplete

| Seed query | Top suggestions returned |
|---|---|
| claude skill for | writing like a human, ui ux design, resume tailoring, human writing, job search, website design, video editing |
| claude code skill for | ui design, code review, website design, writing documentation, video editing, animation, game development |
| ai prompt for | professional headshot, professional linkedin photo, photo editing, resume, color analysis, resume tailoring, human writing, interior design |
| chatgpt prompt for | photo editing, professional headshot, color analysis, resume tailoring, study notes, interior design, resume |
| cursor rules for | ios development, python, react, nextjs, flutter, java spring boot, frontend development |
| cursor rules | vs skills, vs agents.md, best practices, directory, examples |
| agent skill | agent skills github, claude code, specification, standard, library |
| claude code skills | marketplace, github, web design, to reduce token usage, best practices, directory |
| ai agent for | stock trading, applying to jobs, real estate agents, business, personal use |

Reading: writing that sounds human and resume tailoring show up under several different seeds, which is the strongest repeated signal. UI and UX design is the next most frequent. "Cursor rules vs skills" and "vs agents.md" show confusion about formats, which a short README section can answer.

## Google search volume (third-party count)

From "The most popular agent skills: six counts and one ranking" (spoko.space, December 1, 2026), which reports Google Ads monthly averages, December 2025 to October 2026:

| Skill | Searches per month |
|---|---|
| gstack | 49,500 |
| ui-ux-pro-max | 49,500 |
| grill-me | 40,500 |
| Superpowers | 18,100 |
| Caveman | 18,100 |
| Humanizer | 6,600 |
| frontend-design | 6,600 |

Trend direction reported there: searches for "matt pocock skills" rose from 1,300 in March to 90,500 in October; "superpowers claude code" fell from 12,100 in April to 1,600 in October; gstack peaked at 135,000 in April. Humanizer, a writing-like-a-human skill, sits at 6,600 a month.

Google Trends itself returned HTTP 429 to automated requests, so rising and top-query lists from Trends were not collected. "People also ask" boxes were not collected either.

## GitHub

| Search | Result |
|---|---|
| topic: agent-skills (by stars) | anthropics/skills 207k, garrytan/gstack 143k, taste-skill 128k, impeccable 125k, addyosmani/agent-skills 124k, archify (diagram skill) 108k |
| topic: claude-code-skills | claude-code-best-practice 70k, agentic-awesome-skills 51k, planning-with-files 28.5k, claude-skills 31k |
| claude code skills | caveman (token savings) 126k, hallmark (anti-slop design) 70k, marketingskills 66k |
| agent skills prompt injection | NVIDIA/SkillSpector 29k (security scanning for skills), hol-guard 1.1k |
| agent skills diagram svg | Pretty-mermaid-skills 1.6k, svg-diagram 699 |
| agent skills handoff | VESTI-SKILLS 394, others under 110 |
| agent skills human in the loop approval | no relevant result above 63 stars |
| agent skills session handoff resume | 21 repositories, none above 2 stars |
| skill validator lint SKILL.md | agnix 517, others under 20 |
| agent skills evals testing skills | agent-skills-platform 2.4k, ratel 588, microsoft/SkillOpt 19.9k |
| agent skills accessibility audit | squirrelscan 112, uxuiprinciples 36 |

Reading:
- Design taste, coding workflow and token-saving skills are crowded. Writing another one adds little.
- Skill improvement and evaluation draws real interest (SkillOpt 19.9k, agent-skills-platform 2.4k) while most small tools are weak or untested.
- Skills for how a person oversees or approves what an agent does are almost absent, even though the safety side (guards, scanners) is popular.

## X

Searches for "claude code skills", "SKILL.md" and "agent skills github free" on December 11, 2026 returned mostly posts with under 30 likes in the window searched. The highest engagement was on roundup posts about free open-source agent collections (24 likes, 26 bookmarks for one). Several posts mention "approvals" and "agents you can stop anytime", which matches the oversight gap above. The X search API has no engagement filter, so this is a sample, not a ranking.

## What was built from this

| Demand signal | Item |
|---|---|
| Gap: oversight of long-running agents | agent-state-review |
| Diagrams (archify 108k) with consistent brand styling | tokens-to-diagram |
| Safety and quality gates before publishing | post-draft-screener |
| Skill improvement interest (SkillOpt, platform tools) | skill-improvement-loop |
| "claude skill for resume tailoring", "ai prompt for resume tailoring", "job search" | resume-tailor, prompts/resume-tailoring.md |
| "claude skill for writing like a human", Humanizer 6,600 a month | human-prose-edit, prompts/human-writing.md |
| "claude skill for ui ux design", "ui design" | prompts/ui-design-critique.md |

---
name: resume-tailor
description: Tailor a resume to a specific job posting using only facts the candidate supplied. Maps posting requirements to real evidence, rewrites bullets with scope and results, flags gaps as questions instead of filling them with invention, and produces a change log. Use when someone asks to tailor, adapt, tighten or ATS-check a resume or CV for a role, or to prepare for applying to jobs.
---

# Resume tailor

A tailored resume says the same true things in the order and words that a particular reader needs. It never says something new. This skill enforces that line.

## Inputs
1. The candidate's current resume or career notes. Plain text, Markdown or pasted from a document.
2. The job posting (full text, not a summary).
3. Optional: what the candidate wants emphasized, what to leave out, the target length, the region (page length and conventions differ by country).

If either of the first two is missing, ask for it. Do not tailor against a guessed posting.

## Hard rules
- Use only facts present in the candidate's materials or stated in the conversation. Do not add employers, titles, tools, dates, degrees, numbers or outcomes.
- Do not turn a team result into a personal one, or a prototype into a shipped product, or an observation into a measured result.
- If a requirement has no evidence, record it as a gap and ask. Do not stretch nearby experience to cover it.
- Keep wording honest about level: "contributed to" is not "led".
- Never include personal data the application does not need (birth date, marital status, photo) unless the region's convention requires it and the candidate says so.

## Steps
1. **Read the posting.** Extract: the title and level, the five to eight requirements that carry the most weight (look at the order, repetition and "must" language), the tools and methods named, the outcomes the role owns, and the vocabulary the company uses.
2. **Build an evidence map.** For each requirement, list the candidate's matching evidence with a quote or line reference. Mark each: strong, partial, none.
3. **Choose the story.** Pick a one-line headline that the strongest evidence supports. Decide which roles and bullets lead, which shrink, which go.
4. **Rewrite bullets.** For each kept bullet use: what was done, at what scope (team size, users, volume, duration), with what result. Only include scope and results that are in the source. Where a number is missing, keep the bullet qualitative and add it to the questions list.
5. **Match vocabulary.** Use the posting's terms where they mean the same thing as the candidate's. Do not adopt a term for something the candidate did not do.
6. **Format for parsing.** Single column, standard section names, plain bullets, dates in one consistent format, no text in images or tables, skills listed as plain words.
7. **Check.** Compare the new version against the original line by line. Every claim must trace to the source. Remove anything that does not.

## Output
Deliver in this order.

1. The tailored resume, ready to paste.
2. A change log: what moved, what was reworded, what was cut, each with a reason in a few words.
3. A fit table:

| Requirement | Evidence in resume | Strength |
|---|---|---|

4. Gaps and questions, for example "The posting asks for experience with X. Nothing in the resume mentions it. Did you do any? If so, where and at what scale?"
5. One short paragraph on the strongest honest pitch for this role, which the candidate can use in a cover note or interview.

## Notes
- If the fit is weak, say so plainly and say what the gaps are. A good tailoring job can still end with "this role is a stretch".
- Offer to produce a shorter version (one page) and a longer master version, and keep both in sync.
- For companion prompts, see the `prompts/resume-tailoring.md` file in this repository.

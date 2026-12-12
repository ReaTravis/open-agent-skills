---
name: post-draft-screener
description: Screen a social post, thread or blog draft before it is published. Checks for politically charged content (partisan politics, politicians, elections, culture-war topics), adult or sexual content, tags, quotes, replies or links that point to accounts or posts in those categories, claims that can't be verified, and missing credit when content is borrowed or restyled. Returns pass, rewrite or drop with reasons. Use before publishing anything under a person's or brand's name.
---

# Post draft screener

A short gate that runs after a draft is written and before it is published. It decides one of three things: pass, rewrite or drop, and it says why.

The default policy below is a starting point. Edit `references/policy.md` to match the account or brand you work for. If that file has been changed, follow the edited version.

## What to collect first

- The full draft text, including alt text, image text and any hashtags.
- Every account that is tagged, quoted, replied to or linked, and every URL.
- The source of any idea, image, prompt, quote or data point that came from somewhere else.
- Where it will be published, and under whose name.

If any of these is missing, say so in the report. Never mark something as checked when you only assumed it.

## The checks

### 1. Politically charged content
Flag drafts that take up partisan politics, named politicians, elections or campaigns, political parties, or culture-war topics (see the policy file for the working list). Flag the angle as well as the keywords: a joke about a politician is still about a politician. Neutral product facts that happen to mention a government body (a procurement notice, an accessibility standard) are fine.

### 2. Adult or sexual content
Flag sexual or suggestive text, innuendo, adult-industry references and adult imagery, including in alt text and in generated images.

### 3. Tags, quotes, replies and links
For every account or URL in the draft, look at what it is known for and, where tools allow, at its recent posts. If the account or post sits in the categories above, the draft should drop that reference, even when the account is trending and the specific post is harmless. If you can't look the account up, mark it "unchecked" and recommend removing it or checking by hand.

### 4. Claims
List each factual claim (numbers, dates, product behavior, who said what). Mark each as:
- **Verified**: you opened a primary or dated source this session. Name it.
- **Unverified**: plausible, but no source seen. Needs a source, softer wording, or removal.
- **Contradicted**: a source disagrees. Must change.

Keep statements about shipped work, prototypes, observations and measured results separate. A draft that blurs them should be rewritten. Never invent a source or a number to repair a claim.

### 5. Attribution
If the draft borrows or restyles someone else's post, prompt, image, data or idea:
- Confirm the original exists and says what the draft says it does.
- Check that the original author is credited by name or handle and that the draft links to the original.
- Check that the restyle states what changed, and that nothing implies the borrower made the original.
- If the original author is in a flagged category, drop the borrow.

### 6. Tone and safety quick pass
Quick checks, no more: no personal data about third parties, no private or unreleased information, no harassment, no bait lines written to provoke a reaction.

## Decision rules

- **Drop** when the main point depends on a flagged topic, a flagged account, or a claim that can't be made honest. Rewriting would produce a different post.
- **Rewrite** when the problem is removable: a tag, a link, an unsourced number, a missing credit, an ambiguous phrase. Give the exact replacement text.
- **Pass** when every check is clear or marked as not applicable. Passing with unchecked items is a rewrite until they are checked.

When two verdicts apply, take the stricter one.

## Output format

```
# Draft screen: <first few words of the draft>

Verdict: PASS | REWRITE | DROP

## Reasons
| Check | Result | Detail |
|---|---|---|
| Political | clear / flag | quote the words that triggered it |
| Adult | clear / flag | |
| Tags, quotes, links | clear / flag / unchecked | one line per account or URL |
| Claims | clear / flag | one line per unverified or contradicted claim, with the source seen |
| Attribution | clear / flag / n/a | who is credited and where the original is |

## Required changes (REWRITE only)
1. Replace "<original text>" with "<new text>".

## Why drop (DROP only)
One or two sentences naming the check that failed and why a rewrite wouldn't fix it.
```

Keep reasons specific enough that the author can fix the draft without asking a follow-up question.

## Example

Draft: "Matt's new prompt pack restyled in our design system, and a quick take on what the senator said about AI this week."

Verdict: REWRITE. The prompt pack restyle has no link to the original and no named credit. The second clause is about a politician, which is out of policy. Replace with "Restyled the prompt pack from <original author, link> in our design system. What changed: <one line>." and remove the second clause.

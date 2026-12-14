---
id: BUILD-<story id>-r<round>
type: build
status: built
rev: 1
upstream: [STORY-<nn>-<slug>@<rev>]
---

# Build report: <story title> (round <n>)

## Summary for downstream
(at most 8 lines: what changed, revision range, what is not verified)

## Revision range
Baseline <hash> to <hash>

## Tasks
- [x] task, with files touched

## Verification (real output)
| Command | Result |
|---|---|

## Done-when evidence
| Line | Evidence |
|---|---|

## Context escapes
| Opened | Why |
|---|---|

## Task graph
Graph loop cap: 6

| Node | Kind | Exit condition | Covers | Max iterations | Iterations | Next |
|---|---|---|---|---|---|---|
| plan | plan | tasks listed, each tied to a covered requirement | none | 1 | 0 | do |
| do | do | the change is written and the narrow tests run | <requirement IDs> | 3 | 0 | check |
| check | check | every covered requirement passes with evidence | <requirement IDs> | 3 | 0 | done, do |
| done | end | the requirement trace shows pass with evidence for every covered requirement | <requirement IDs> | 1 | 0 | none |

## Requirement trace
| Requirement | Check | Evidence | Result |
|---|---|---|---|
| <ID> | <test or command> | <output excerpt, file and line, or screenshot path> | pass / fail |

## Deviations and proposals
Anything that differs from the story, and any proposed change to upstream artifacts.

## Human steps remaining
none | what the person must still do

## Not verified
What you could not run or see, and why.

## Handoff
- Decided in conversation:
- Options rejected, and why:
- Open questions:
- Assumptions: [confirm: <who>]

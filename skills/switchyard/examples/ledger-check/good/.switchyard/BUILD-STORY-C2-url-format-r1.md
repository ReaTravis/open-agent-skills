---
id: BUILD-STORY-C2-url-format-r1
type: build
status: built
rev: 1
upstream: [STORY-C2-url-format@1]
---

# BUILD-STORY-C2-url-format-r1

## Summary for downstream
STORY-C2-url-format built.

## Revision range
Baseline a1 to b2

## Task graph
Graph loop cap: 4

| Node | Kind | Exit condition | Covers | Max iterations | Iterations | Next |
|---|---|---|---|---|---|---|
| plan | plan | tasks listed in this report, each tied to a covered requirement | none | 1 | 1 | do |
| do | do | the change is written and the narrow tests run | C-01 | 3 | 1 | check |
| check | check | every covered requirement passes with evidence | C-01 | 3 | 1 | done, do |
| done | end | the requirement trace shows pass with evidence for every covered requirement | C-01 | 1 | 1 | none |

## Requirement trace
| Requirement | Check | Evidence | Result |
|---|---|---|---|
| C-01 | npm test -- url | src/views/url.test.ts:9, round trip keeps filters | pass |

## Handoff
- Decided in conversation: nothing beyond the body.
- Options rejected, and why: none.
- Open questions: none.
- Assumptions: [confirm: person] none open.

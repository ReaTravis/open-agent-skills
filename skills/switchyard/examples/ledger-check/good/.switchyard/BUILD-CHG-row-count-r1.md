---
id: BUILD-CHG-row-count-r1
type: build
status: built
rev: 1
upstream: [CHG-row-count@1]
approved_by: 
approved_on: 
---

# BUILD-CHG-row-count-r1

## Summary for downstream
Short summary for the next skill.

## Revision range
Baseline a1 to b2

## Task graph
Graph loop cap: 4

| Node | Kind | Exit condition | Covers | Max iterations | Iterations | Next |
|---|---|---|---|---|---|---|
| plan | plan | tasks listed in this report, each tied to a covered requirement | none | 1 | 1 | do |
| do | do | the change is written and the narrow tests run | CHG/a | 3 | 1 | check |
| check | check | every covered requirement passes with evidence | CHG/a | 3 | 1 | done, do |
| done | end | the requirement trace shows pass with evidence for every covered requirement | CHG/a | 1 | 1 | none |

## Requirement trace
| Requirement | Check | Evidence | Result |
|---|---|---|---|
| CHG/a | npm test -- row-count | src/table/row-count.test.ts:18, 2 passed | pass |

## Handoff
- Decided in conversation: nothing beyond the body.
- Options rejected, and why: none.
- Open questions: none.
- Assumptions: [confirm: person] none open.

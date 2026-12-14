---
id: BUILD-STORY-01-save-view-r3
type: build
status: built
rev: 1
upstream: [STORY-01-save-view@1]
approved_by: 
approved_on: 
---

# BUILD-STORY-01-save-view-r3

## Summary for downstream
Short summary for the next skill.

## Revision range
Baseline a1 to b2

## Task graph
Graph loop cap: 4

| Node | Kind | Exit condition | Covers | Max iterations | Iterations | Next |
|---|---|---|---|---|---|---|
| plan | plan | tasks listed | none | 1 | 1 | do |
| do | do | the change is written | R-01/a | 3 | 1 | check |
| check | check |  | R-01/a | 2 | 4 | done, do |
| polish | do | copy reviewed | none | 1 | 1 | done |
| done | end | trace passes with evidence | R-01/a | 1 | 1 | none |

## Requirement trace
| Requirement | Check | Evidence | Result |
|---|---|---|---|
| R-01/a | npm test -- save-view |  | fail |
| R-09/z | npm test -- save-view | save.test.ts:42 | pass |

## Handoff
- Decided in conversation: nothing beyond the body.
- Options rejected, and why: none.
- Open questions: none.
- Assumptions: [confirm: person] none open.

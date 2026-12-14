## Task graph
Graph loop cap: 6

| Node | Kind | Exit condition | Covers | Max iterations | Iterations | Next |
|---|---|---|---|---|---|---|
| plan | plan | <exit condition> | none | 1 | 0 | do |
| do | do | <exit condition> | <requirement IDs> | 3 | 0 | check |
| check | check | every covered requirement passes with evidence | <requirement IDs> | 3 | 0 | done, do |
| done | end | the requirement trace shows pass with evidence for every covered requirement | <requirement IDs> | 1 | 0 | none |

## Requirement trace
| Requirement | Check | Evidence | Result |
|---|---|---|---|
| <ID> | <test or command> | <output excerpt, file and line, or screenshot path> | pass / fail |

---
id: RESULT-W<wave><track>
type: track-result
status: built
rev: 1
upstream: [WAVES-<epic>@<rev>]
---

# Track result: wave <n>, track <letter>

Keep this to one screen. Do not paste the transcript.

## Summary for downstream
(at most 6 lines)

## Stories
| Story | Status | Review verdict |
|---|---|---|

## What changed
| File | Change, one line |
|---|---|

## Revision range
Baseline <hash> to <hash>, branch wave<n>-track<letter>

## Task graph
Graph loop cap: 6

| Node | Kind | Exit condition | Covers | Max iterations | Iterations | Next |
|---|---|---|---|---|---|---|
| plan | plan | the track's stories and their requirement IDs listed | none | 1 | 0 | do |
| do | do | the stories are built in this track's worktree | <requirement IDs> | 3 | 0 | check |
| check | check | every requirement the track owns passes with evidence | <requirement IDs> | 3 | 0 | done, do |
| done | end | the requirement trace shows pass with evidence for every owned requirement | <requirement IDs> | 1 | 0 | none |

## Requirement trace
| Requirement | Check | Evidence | Result |
|---|---|---|---|
| <ID> | <test or command> | <output excerpt, file and line, or screenshot path> | pass / fail |

## Decisions
- Decision, and where it is recorded.

## Contracts
- Consumed, as planned or changed.
- Produced, as planned or changed.

## Open issues
- Issue, severity, suggested owner.

## Out-of-pack reads
| Opened | Why |
|---|---|

## Wiki updates
- Page added or changed.

## Verification (real output)
| Command | Result |
|---|---|

## Handoff
- Decided in conversation:
- Options rejected, and why:
- Open questions:
- Assumptions: [confirm: <who>]

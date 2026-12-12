# Agent state review: <name>

Reviewed: <artifacts>. Not available: <artifacts>.

## State coverage
| State | Designed | Visible to human | Note |
|---|---|---|---|
| Queued | | | |
| Working | | | |
| Waiting on a human | | | |
| Blocked | | | |
| Stuck or looping | | | |
| Done | | | |
| Failed | | | |
| Handed off | | | |

## Findings, most severe first
1. [Severity] State or check: what happens to the person. Fix: one concrete change.

## Checklist
- [ ] Every state needing a person names who and by when
- [ ] Last check and next check are shown
- [ ] Pause, stop, edit and take over are reachable from every active state
- [ ] Partial results are labeled and usable
- [ ] Done shows evidence and an undo path
- [ ] State wording matches across detail, list, notification and log

## Open questions
- 

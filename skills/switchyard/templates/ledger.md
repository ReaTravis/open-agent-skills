# Switchyard ledger

Updated by every Switchyard skill on its own row. Never delete rows. Add a note instead.
Check this ledger and the artifacts beside it with `scripts/ledger_check.py` from the switchyard skill folder.

## Work items
Lane set by is `triage` when the six answers decided the lane. When a person changed the lane, write their name.

| Item | Lane | Triage (Q1 to Q6) | Lane set by | Loop count | Next skill |
|---|---|---|---|---|---|
| | light / full | six answers, yes or no, comma separated | triage / <person name> | 0 | |

## Artifacts
One row per artifact file. Status, Rev and Approved by must match the artifact's frontmatter.

| ID | Type | Status | Rev | Upstream | Approved by |
|---|---|---|---|---|---|
| | brief / spec / design / interaction / story / change / build / review / retro / replan / waves / gate / track-result | draft / awaiting-approval / approved / stale / built / done | 1 | ID@rev | |

## Status history
One row per status change, in order, starting from `new`. By is the skill name (it starts with `switchyard`) or the person's name. Only a person may set `approved` or `done`.
Add a row `<date> | <ID> | <status> | takeover | <person>` when a person takes over a story after two fix verdicts. A takeover row does not change the status.
Add a row `<date> | <ID> | <status> | escalation | <person>` when a task graph reaches its loop cap and the work goes to a person. An escalation row does not change the status.

| Date | Artifact | From | To | By |
|---|---|---|---|---|

## Out-of-pack reads
One row each time a builder opens something outside its story's read list or its track's context pack. Track is the wave and track, such as W2A, or the story ID for work outside waves.

| Date | Track | Opened | Why |
|---|---|---|---|

## Notes
Dated one-liners: overrides, escalations, reasons a row went stale.

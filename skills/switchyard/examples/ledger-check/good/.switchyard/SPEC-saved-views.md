---
id: SPEC-saved-views
type: spec
status: approved
rev: 1
upstream: [BRIEF-saved-views@1]
approved_by: Travis
approved_on: 2026-12-14
---

# SPEC-saved-views

## Summary for downstream
Short summary for the next skill.

## Requirements
### R-01 Save the current filters as a named view
- R-01/a Given filters are set, when the user saves a view with a name, then the view appears in the list.
- R-01/b Given a saved view, when the page reloads, then the view is still listed.

### R-02 Apply a saved view
- R-02/a Given a saved view, when the user picks it, then the table shows its filters.

## Constraints
- C-01 Saved views stay in the browser and are not sent to a server.

## Handoff
- Decided in conversation: nothing beyond the body.
- Options rejected, and why: none.
- Open questions: none.
- Assumptions: [confirm: person] none open.

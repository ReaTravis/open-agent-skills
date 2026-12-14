# Artifact header

Every artifact in `.switchyard/` starts with this frontmatter and a short summary, and ends with a handoff block. An artifact file is named after its ID, for example `SPEC-saved-views.md`.

```markdown
---
id: SPEC-saved-views
type: brief | spec | design | interaction | story | change | build | review | retro | replan | waves | gate | track-result | graph
status: draft | awaiting-approval | approved | stale | built | done
rev: 1
upstream: [BRIEF-saved-views@2]
approved_by:
approved_on:
---

## Summary for downstream
Twelve lines at most. What a downstream skill must know to work without reading the rest. Name the section anchors worth opening.

(body)

## Handoff
- Decided in conversation:
- Options rejected, and why:
- Open questions:
- Assumptions: each tagged [confirm: <who>]
```

Rules
- `upstream` pins the revision each artifact was written against. If an upstream `rev` moves, this artifact is stale.
- Every status change is also a row in the ledger's Status history.
- Only a person sets `approved` or `done`, and fills `approved_by` and `approved_on`.
- The summary is written last and checked against the body before the checkpoint.

Legal status changes
- new to draft, or new to built for a build report
- draft to awaiting-approval, awaiting-approval to draft, awaiting-approval to approved
- approved to built (story or change card), built to done (story or change card)
- any status except stale to stale
- stale to draft, stale to awaiting-approval, stale to approved (a person confirms a revalidation), stale to built (a build report kept after revalidation)
- done to stale

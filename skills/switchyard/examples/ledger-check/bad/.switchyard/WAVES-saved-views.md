---
id: WAVES-saved-views
type: waves
status: approved
rev: 2
upstream: [SPEC-saved-views@2]
approved_by: Travis
approved_on: 2026-12-14
---

# Wave plan: saved views

## Summary for downstream
Wave 1 pins the saved view type, storage interface and URL format.
Wave 2 builds saving and listing views on those contracts, in parallel.
Integration owner for both waves: Travis.
Wave 1 gate approved. Wave 2 tracks built.

## Wave 1 (contracts, detailed)
Integration owner: Travis
Merge order: A, B

### Track A
- Stories: STORY-C1-view-model
- Owns:
  - src/views/types.ts
  - src/views/storage/
- Consumes: none
- Produces: CONTRACT-view-model, CONTRACT-storage
- Depends on waves: none
- Worktree: ../app-w1a
- Context pack (8 entries or fewer):
  1. wiki:saved-views
  2. wiki:saved-views-storage
  3. DESIGN-saved-views section D-01
- Budget: 500 lines
- Status: done

### Track B
- Stories: STORY-C2-url-format
- Owns:
  - src/views/url.ts
  - src/views/storage/keys.ts
- Consumes: none
- Produces: CONTRACT-view-url
- Depends on waves: none
- Worktree: ../app-w1b
- Context pack (8 entries or fewer):
  1. wiki:saved-views
  2. UX-saved-views section M-01
- Budget: 400 lines
- Status: done

## Wave 2 (detailed after the wave 1 gate)
Integration owner: Travis
Merge order: A, B

### Track A
- Stories: STORY-01-save-view
- Owns:
  - src/views/save/
- Consumes: CONTRACT-view-model, CONTRACT-storage
- Produces: none
- Depends on waves: 1
- Worktree: ../app-w2a
- Context pack (8 entries or fewer):
  1. wiki:saved-views-story-01
  2. wiki:saved-views-storage
  3. UX-saved-views section M-01
  4. wiki:saved-views
  5. SPEC-saved-views section R-01
  6. DESIGN-saved-views section D-01
  7. src/views/types.ts
  8. src/views/url.ts
  9. context.md
- Budget: 600 lines
- Status: built

### Track B
- Stories: STORY-02-list-views
- Owns:
  - src/views/list/
- Consumes: CONTRACT-storage, CONTRACT-view-url
- Produces: none
- Depends on waves: 2
- Worktree: ../app-w2b
- Context pack (8 entries or fewer):
  1. wiki:saved-views
  2. wiki:saved-views-storage
  3. src/views/url.ts
- Budget: 600 lines
- Status: built

## Wave 3 (coarse)
- STORY-03-share-view: share a saved view by link. Uses CONTRACT-view-url.

## Handoff
- Decided in conversation: wave 1 owns contracts only, no UI.
- Options rejected, and why: one track per story in wave 2 was rejected because saving and listing share no files.
- Open questions: none.
- Assumptions: [confirm: person] sharing stays in wave 3.

---
id: WAVES-<epic>
type: waves
status: draft
rev: 1
upstream: [SPEC-<epic>@<rev>]
approved_by:
approved_on:
---

# Wave plan: <epic>

## Summary for downstream
(at most 8 lines: waves, tracks, integration owner)

## Wave 1 (contracts, detailed)
Integration owner: <name>
Merge order: A, B

### Track A
- Stories: STORY-<nn>-<slug>
- Owns:
  - src/contracts/
- Consumes: none
- Produces: CONTRACT-<name>
- Depends on waves: none
- Worktree: ../<project>-w1a
- Context pack (8 entries or fewer):
  1. wiki:<page-id>
- Budget: 600 lines
- Status: planned

### Track B
- Stories: STORY-<nn>-<slug>
- Owns:
  - src/types/
- Consumes: none
- Produces: CONTRACT-<name>
- Depends on waves: none
- Worktree: ../<project>-w1b
- Context pack (8 entries or fewer):
  1. wiki:<page-id>
- Budget: 600 lines
- Status: planned

## Wave 2 (detailed after the wave 1 gate)
Integration owner: <name>
Merge order: A, B

### Track A
- Stories: STORY-<nn>-<slug>
- Owns:
  - src/<area>/
- Consumes: CONTRACT-<name>
- Produces: none
- Depends on waves: 1
- Worktree: ../<project>-w2a
- Context pack (8 entries or fewer):
  1. wiki:<page-id>
- Budget: 600 lines
- Status: planned

## Wave 3 (coarse)
- STORY-<nn>-<slug>: one-line intent

## Handoff
- Decided in conversation:
- Options rejected, and why:
- Open questions:
- Assumptions: [confirm: <who>]

# Switchyard ledger

## Work items
| Item | Lane | Triage (Q1 to Q6) | Lane set by | Loop count | Next skill |
|---|---|---|---|---|---|
| saved-views | full | no, no, yes, yes, no, no | triage | 0 | switchyard-retro |
| row-count | light | yes, yes, yes, yes, yes, yes | triage | 0 | switchyard-review |
| export-csv | full | yes, yes, yes, yes, yes, yes | Travis | 0 | switchyard-brief |

## Artifacts
| ID | Type | Status | Rev | Upstream | Approved by |
|---|---|---|---|---|---|
| BRIEF-saved-views | brief | approved | 1 |  | Travis |
| SPEC-saved-views | spec | approved | 1 | BRIEF-saved-views@1 | Travis |
| DESIGN-saved-views | design | approved | 1 | SPEC-saved-views@1 | Travis |
| UX-saved-views | interaction | approved | 1 | SPEC-saved-views@1 | Travis |
| STORY-01-save-view | story | done | 1 | SPEC-saved-views@1 | Travis |
| BUILD-STORY-01-save-view-r1 | build | built | 1 | STORY-01-save-view@1 |  |
| BUILD-STORY-01-save-view-r2 | build | built | 1 | STORY-01-save-view@1 |  |
| REVIEW-STORY-01-save-view-r1 | review | awaiting-approval | 1 | BUILD-STORY-01-save-view-r1@1 |  |
| REVIEW-STORY-01-save-view-r2 | review | awaiting-approval | 1 | BUILD-STORY-01-save-view-r2@1 |  |
| CHG-row-count | change | built | 1 |  |  |
| BUILD-CHG-row-count-r1 | build | built | 1 | CHG-row-count@1 |  |
| STORY-C1-view-model | story | done | 1 | SPEC-saved-views@1 | Travis |
| STORY-C2-url-format | story | done | 1 | SPEC-saved-views@1 | Travis |
| STORY-02-list-views | story | built | 1 | SPEC-saved-views@1 | Travis |
| REVIEW-STORY-C1-view-model-r1 | review | awaiting-approval | 1 | BUILD-STORY-C1-view-model-r1@1, STORY-C1-view-model@1 |  |
| REVIEW-STORY-C2-url-format-r1 | review | awaiting-approval | 1 | BUILD-STORY-C2-url-format-r1@1, STORY-C2-url-format@1 |  |
| BUILD-STORY-C1-view-model-r1 | build | built | 1 | STORY-C1-view-model@1 |  |
| BUILD-STORY-C2-url-format-r1 | build | built | 1 | STORY-C2-url-format@1 |  |
| BUILD-STORY-02-list-views-r1 | build | built | 1 | STORY-02-list-views@1 |  |
| WAVES-saved-views | waves | approved | 2 | SPEC-saved-views@1 | Travis |
| RESULT-W1A | track-result | built | 1 | WAVES-saved-views@2 |  |
| RESULT-W1B | track-result | built | 1 | WAVES-saved-views@2 |  |
| RESULT-W2A | track-result | built | 1 | WAVES-saved-views@2 |  |
| RESULT-W2B | track-result | built | 1 | WAVES-saved-views@2 |  |
| GATE-W1-saved-views | gate | approved | 1 | WAVES-saved-views@2 | Travis |

## Status history
| Date | Artifact | From | To | By |
|---|---|---|---|---|
| 2026-12-14 | BRIEF-saved-views | new | draft | switchyard-brief |
| 2026-12-14 | BRIEF-saved-views | draft | awaiting-approval | switchyard-brief |
| 2026-12-14 | BRIEF-saved-views | awaiting-approval | approved | Travis |
| 2026-12-14 | SPEC-saved-views | new | draft | switchyard-spec |
| 2026-12-14 | SPEC-saved-views | draft | awaiting-approval | switchyard-spec |
| 2026-12-14 | SPEC-saved-views | awaiting-approval | approved | Travis |
| 2026-12-14 | DESIGN-saved-views | new | draft | switchyard-architecture |
| 2026-12-14 | DESIGN-saved-views | draft | awaiting-approval | switchyard-architecture |
| 2026-12-14 | DESIGN-saved-views | awaiting-approval | approved | Travis |
| 2026-12-14 | UX-saved-views | new | draft | switchyard-interaction |
| 2026-12-14 | UX-saved-views | draft | awaiting-approval | switchyard-interaction |
| 2026-12-14 | UX-saved-views | awaiting-approval | approved | Travis |
| 2026-12-14 | STORY-01-save-view | new | draft | switchyard-slice |
| 2026-12-14 | STORY-01-save-view | draft | awaiting-approval | switchyard-slice |
| 2026-12-14 | STORY-01-save-view | awaiting-approval | approved | Travis |
| 2026-12-14 | STORY-01-save-view | approved | built | switchyard-build |
| 2026-12-14 | STORY-01-save-view | built | done | Travis |
| 2026-12-14 | BUILD-STORY-01-save-view-r1 | new | built | switchyard-build |
| 2026-12-14 | BUILD-STORY-01-save-view-r2 | new | built | switchyard-build |
| 2026-12-14 | REVIEW-STORY-01-save-view-r1 | new | draft | switchyard-review |
| 2026-12-14 | REVIEW-STORY-01-save-view-r1 | draft | awaiting-approval | switchyard-review |
| 2026-12-14 | REVIEW-STORY-01-save-view-r2 | new | draft | switchyard-review |
| 2026-12-14 | REVIEW-STORY-01-save-view-r2 | draft | awaiting-approval | switchyard-review |
| 2026-12-13 | CHG-row-count | new | draft | switchyard-change-card |
| 2026-12-13 | CHG-row-count | draft | awaiting-approval | switchyard-change-card |
| 2026-12-13 | CHG-row-count | awaiting-approval | approved | Travis |
| 2026-12-13 | CHG-row-count | approved | built | switchyard-build |
| 2026-12-13 | BUILD-CHG-row-count-r1 | new | built | switchyard-build |
| 2026-12-14 | WAVES-saved-views | new | draft | switchyard-waves |
| 2026-12-14 | WAVES-saved-views | draft | awaiting-approval | switchyard-waves |
| 2026-12-14 | WAVES-saved-views | awaiting-approval | approved | Travis |
| 2026-12-14 | RESULT-W1A | new | built | switchyard-build |
| 2026-12-14 | RESULT-W1B | new | built | switchyard-build |
| 2026-12-14 | GATE-W1-saved-views | new | draft | switchyard-waves |
| 2026-12-14 | GATE-W1-saved-views | draft | awaiting-approval | switchyard-waves |
| 2026-12-14 | GATE-W1-saved-views | awaiting-approval | approved | Travis |
| 2026-12-14 | RESULT-W2A | new | built | switchyard-build |
| 2026-12-14 | RESULT-W2B | new | built | switchyard-build |
| 2026-12-14 | STORY-C1-view-model | new | draft | switchyard-slice |
| 2026-12-14 | STORY-C1-view-model | draft | awaiting-approval | switchyard-slice |
| 2026-12-14 | STORY-C1-view-model | awaiting-approval | approved | Travis |
| 2026-12-14 | STORY-C1-view-model | approved | built | switchyard-build |
| 2026-12-14 | STORY-C1-view-model | built | done | Travis |
| 2026-12-14 | STORY-C2-url-format | new | draft | switchyard-slice |
| 2026-12-14 | STORY-C2-url-format | draft | awaiting-approval | switchyard-slice |
| 2026-12-14 | STORY-C2-url-format | awaiting-approval | approved | Travis |
| 2026-12-14 | STORY-C2-url-format | approved | built | switchyard-build |
| 2026-12-14 | STORY-C2-url-format | built | done | Travis |
| 2026-12-14 | STORY-02-list-views | new | draft | switchyard-slice |
| 2026-12-14 | STORY-02-list-views | draft | awaiting-approval | switchyard-slice |
| 2026-12-14 | STORY-02-list-views | awaiting-approval | approved | Travis |
| 2026-12-14 | STORY-02-list-views | approved | built | switchyard-build |
| 2026-12-14 | REVIEW-STORY-C1-view-model-r1 | new | draft | switchyard-review |
| 2026-12-14 | REVIEW-STORY-C1-view-model-r1 | draft | awaiting-approval | switchyard-review |
| 2026-12-14 | REVIEW-STORY-C2-url-format-r1 | new | draft | switchyard-review |
| 2026-12-14 | REVIEW-STORY-C2-url-format-r1 | draft | awaiting-approval | switchyard-review |
| 2026-12-14 | BUILD-STORY-C1-view-model-r1 | new | built | switchyard-build |
| 2026-12-14 | BUILD-STORY-C2-url-format-r1 | new | built | switchyard-build |
| 2026-12-14 | BUILD-STORY-02-list-views-r1 | new | built | switchyard-build |

## Notes
- 2026-12-14 export-csv moved to the full lane by Travis because it touches billing.

## Out-of-pack reads
One row each time a builder opens something outside its story's read list or its track's context pack. Track is the wave and track, or the story ID for work outside waves.

| Date | Track | Opened | Why |
|---|---|---|---|
| 2026-12-14 | W2A | src/views/list/ | wanted to see how the list reads a view |

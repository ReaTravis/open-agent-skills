# How Switchyard improves itself

Switchyard improves at two levels. The workflow level looks at how the whole process ran. The agent level looks at how one role's skill or agent definition behaved. Both propose changes from evidence, and a person approves every change. Nothing rewrites itself.

## Workflow-level loop

```mermaid
flowchart TD
  A["Epic or milestone ends"] --> B["switchyard-retro"]
  B --> C["Evidence: ledger rows, review findings,<br/>replan notes, wiki log and lint"]
  C --> D["Patterns: repeated origin layers,<br/>context escapes, escalations, stale pages"]
  D --> E["Proposed edits to context.md,<br/>templates, skills or triage questions"]
  E --> F{"Person approves<br/>each edit"}
  F -->|"approved"| G["Edit applied, logged in the lessons file"]
  F -->|"declined"| H["Logged with the reason"]
  G --> I["Next epic starts from the updated files"]
  H --> I
```

1. The retro reads the ledger, the review findings, the replan notes, and the wiki log.
2. It counts review rounds, replans, light-lane escalations and context escapes, and looks for repeats.
   With waves, it also reads the out-of-pack rate per wave and the wave gate records. A rising out-of-pack rate points to slicing: tracks too broad, packs missing a page, or a contract that wave 1 did not pin. Merge conflicts at a gate point to ownership in the wave plan.
   It also counts loop-cap hits, the escalation rows in the ledger, and trace failures: requirement trace entries that were missing, failing or without evidence when review or the checker caught them. Repeated cap hits on one role point to a graph that is too broad or checks that cannot pass as written. Repeated trace failures point to a builder that sets built too early or to requirements that are hard to evidence.
3. It proposes one edit per pattern, each citing its evidence and naming the file it changes.
4. The person approves or declines each edit separately. Only approved edits are applied.
5. The result goes into `.switchyard/LESSONS.md`, in the format of the skill-improvement-loop lessons template, so a later retro does not propose an edit that was already rejected without new evidence.

## Agent-level loop

```mermaid
flowchart TD
  A["Review finding or checkpoint<br/>correction, with an origin layer"] --> B["Group by the role that<br/>produced the artifact"]
  B --> C["Propose: one edit to that role's<br/>skill or agent definition"]
  C --> D["Probe: run the edit alone on<br/>the same three to five tasks"]
  D --> E{"Flaw fixed<br/>without regressions?"}
  E -->|"yes"| F["Compose the winning edits"]
  E -->|"no"| G["Reject and record why"]
  F --> H{"Person approves<br/>the diff"}
  H -->|"approved"| I["Adopt, keep the old version"]
  H -->|"declined"| G
```

1. Findings carry an origin layer. Findings and checkpoint corrections are grouped by the role that wrote the artifact: brief to the analyst, spec to product, design to the architect, interaction to the interaction designer, story to the planner, code to the builder, and a wrong verdict to the reviewer.
2. Each role's repeated flaws become candidate edits to its skill or its agent definition.
3. The edits go through the repository's [skill-improvement-loop](../../skill-improvement-loop) skill, which uses the same Propose, Probe, Compose method: propose one edit per flaw, probe each edit alone on the same tasks, compose the edits that fixed their flaw without regressions, and record the evidence in a lessons file.
4. The person sees the diff, the tasks used and the lessons, and decides. The previous version is kept so the change can be reverted in one step.

## What is automated and what a person approves

| Step | Who does it |
|---|---|
| Collect evidence from the ledger, reviews and wiki | Automated |
| Find patterns and draft proposed edits | Automated |
| Probe edits on the same tasks and compare results | Automated, with a person's review when available |
| Approve or decline each edit | Person |
| Apply an approved edit | Automated, after approval |
| Approve artifacts and mark work done | Person |

## Guardrails the loop never edits
These stay fixed unless a person changes them directly:
- Only a person sets approved or done.
- Delegation goes one level deep, and only the reviewer starts helpers.
- The fix-round limit of two before a person takes over.
- Every lane override records who made it.
- Read lists and track context packs hold at most eight entries, and wiki pages stay within their size limits.
- Two tracks in one wave never own the same files, and a person approves every wave gate.
- Every task graph node has an exit condition and a loop cap, and built, accept and done need a passing requirement trace with evidence.

The skill-improvement-loop skill already marks any edit that loosens a safety or approval rule as needing human sign-off. For these guardrails, the loop does not propose edits at all. It reports the observation and leaves the decision to the person.

---
name: agent-state-review
description: Review a UI, spec or flow for an AI agent and check that every agent state (queued, working, waiting on a human, blocked, stuck or looping, done, failed, handed off) is designed and visible to the person responsible. Use when someone shares an agent interface, a product spec, a flow diagram or a prototype and wants gaps found before build or launch. Produces a short checklist report with findings ranked by severity.
---

# Agent state review

An agent is rarely wrong in one dramatic way. More often it sits in a state nobody designed, and the person who needs to act can't tell. This skill reviews a design for that problem.

## When to use it

- A spec, screen set, prototype, flow diagram or PR touches an AI agent that runs longer than a single reply.
- Someone asks "what are we missing?" about an agent experience.
- Before a launch review of anything with background work, approvals or handoffs.

Skip it for single-turn chat with no tools and no waiting.

## Inputs

Ask for, or look for, whichever of these exist: screenshots or frames, the spec or PRD, the state machine or flow, notification and email copy, the permission model, and any logs showing real runs. If a state has no artifact, record it as "not designed" rather than guessing what it probably looks like.

## The eight states

For each state, check that the human can tell it apart from the others at a glance, in the main view and in any summary view (list rows, notifications, badges).

| State | What the human must be able to see |
|---|---|
| Queued | Position or reason for waiting, an estimate if one exists, a way to reorder or cancel |
| Working | Current step in plain words, how long it has been running, what it touched so far |
| Waiting on a human | Exactly what is needed, who it is addressed to, what happens if nobody answers, a deadline or default |
| Blocked | The thing in the way (missing access, failed dependency, ambiguous goal), and who can clear it |
| Stuck or looping | A visible signal that progress stopped: repeated actions, no new output, step or time budget used. The agent should say so before the human has to notice |
| Done | What was produced, where it lives, what was checked, what was not, and how to undo it |
| Failed | What failed, what was already changed, whether it is safe to retry, and the partial output |
| Handed off | Who owns it now (human or another agent), the context that travelled with it, and how to take it back |

## Cross-cutting checks

Run these across all states.

1. **Who acts, and when.** Every state that needs a person names that person or role, says what they should do, and says by when. "Someone should look at this" is a finding.
2. **Last check and next check.** For anything that polls, monitors or waits: show when the agent last checked, what it found, and when it will check again. A spinner with no timestamp hides a dead process as well as a live one.
3. **Override and takeover.** At any point the human can pause, stop, edit the plan or the current step, answer in place of the agent, or take the work over by hand. Check that taking over keeps the context (the agent's notes, what was done, what remains) and that handing back is possible.
4. **Partial results.** When the agent can't finish, it reports what it did finish, with the output usable on its own. Check that partial work is labeled as partial, separated from verified work, and cleaned up or clearly left in place.
5. **Evidence over assertion.** "Done" links to the artifact or the check that proves it. Confidence claims show their basis.
6. **Where state shows up.** The same state reads the same way in the detail view, the list, the notification and the audit log. Mismatched wording across surfaces is a finding.
7. **Time.** Long waits have a visible clock, and stale states expire or escalate instead of sitting forever.

## Procedure

1. List the states the design actually shows. Map each to the eight above. Mark any that is missing, merged with another, or only shown in an error toast.
2. For each state that exists, walk the table row and the seven cross-cutting checks. Note what is present, thin or absent.
3. Walk two transitions that people get wrong: working to waiting-on-human (does the human learn about it?), and working to stuck (does anything notice?).
4. Rank every gap with the severity scale below.
5. Write the report in the format below. Keep it short. One line per finding, with a concrete suggested fix.

## Severity scale

- **Critical**: the human can't learn they must act, can't stop the agent, or can't take over; or an irreversible action has no visible gate.
- **High**: a state is missing or indistinguishable from another; no last-check or next-check information on a long-running task; failure leaves unknown changes behind.
- **Medium**: the state exists but lacks who, when or what-next; partial results are unlabeled; wording differs across surfaces.
- **Low**: polish, naming, ordering, copy tone.

## Output format

Use this shape and nothing longer unless asked.

```
# Agent state review: <name of the thing reviewed>

Reviewed: <artifacts examined>. Not available: <artifacts missing>.

## State coverage
| State | Designed | Visible to human | Note |
|---|---|---|---|
| Queued | yes / partial / no | yes / partial / no | one line |
(one row per state)

## Findings, most severe first
1. [Critical] <state or check>: <what happens to the person>. Fix: <one concrete change>.
2. [High] ...

## Checklist
- [ ] Every state needing a person names who and by when
- [ ] Last check and next check are shown
- [ ] Pause, stop, edit and take over are reachable from every active state
- [ ] Partial results are labeled and usable
- [ ] Done shows evidence and an undo path
- [ ] State wording matches across detail, list, notification and log

## Open questions
- <things that need an answer from the team>
```

## Example finding

> [High] Stuck or looping: the run view shows "Working..." with an animated indicator for as long as the process lives. A run that has retried the same failing call for twenty minutes looks identical to a healthy one. Fix: show the current step and its elapsed time, and after a set number of repeated actions switch the state to "Stuck, needs input" with the last three actions listed.

## Notes for the reviewer

- Review the design, not the model. If the question is whether the agent's answers are right, that is a different review.
- Prefer quoting the artifact ("the toast on frame 7 says...") over paraphrasing, so findings can be checked.
- If you can only see screens, say so. Flows you can't see are open questions, not findings.

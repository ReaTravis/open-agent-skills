---
name: skill-improvement-loop
description: Improve a skill, prompt or agent instruction file through a repeatable propose, probe and compose loop that keeps a lessons file between runs. Use when a skill gives uneven results, when someone asks to tune, tighten or evaluate a prompt or SKILL.md, or when a team wants its agent instructions to get better with use instead of being rewritten by hand. Works without ground-truth scores by comparing behavior on the same tasks.
---

# Skill improvement loop

Instruction files drift. A rule gets added after one bad run and nobody checks whether it helped. This skill turns tuning into a small experiment with a paper trail.

The shape is a published idea in agent research: propose edits, probe what each edit does on the same task, compose a better version from the contrasts, and keep evidence-backed lessons for next time. This skill is a plain-language, tool-agnostic version of that loop. Background: [references/background.md](references/background.md).

## When to use it

- A skill or prompt works on some inputs and not others.
- Someone wants a skill "tightened" and there is no test suite.
- A skill has grown by accretion and nobody knows which lines matter.

Skip it when the instruction is used once. Edit it by hand.

## What you need

- The target file (a SKILL.md, a prompt, a rules file).
- Three to five realistic tasks the target should handle, including at least one hard or odd one. Ask the user for them or pull them from past real uses. Do not invent flattering ones.
- A way to run the target on a task: the agent itself, a subagent, or the user pasting outputs.
- A lessons file. Create it from [templates/LESSONS.md](templates/LESSONS.md) if none exists, and read it first if one does.

## The loop

### 0. Read the lessons
Read `LESSONS.md` before changing anything. Do not re-propose an edit it records as tried and rejected unless the evidence has changed.

### 1. Baseline
Run the unmodified target on every task. Save each output. Write down, per task, what a reviewer would flag: wrong, missing, bloated, risky, off-format. Be specific and quote the output.

### 2. Propose
List candidate edits, each tied to an observed flaw from step 1. Format:

```
E3: add a verification step before the final answer
Flaw: task 2 returned a result without checking it against the input
Expected effect: task 2 output includes a check, other tasks unchanged
```

Rules for proposals:
- One flaw per edit. One change per edit.
- Prefer deleting or tightening over adding. A shorter target with the same behavior is a win.
- Never add an instruction that merely restates the flaw ("do not be vague"). Say what to do instead.
- Mark any edit that loosens a safety or approval rule as REQUIRES HUMAN SIGN-OFF and do not adopt it automatically.

### 3. Probe
Apply each edit on its own, run the same tasks, and compare against the baseline output by output. Record, per edit:
- Did the flaw it targeted go away?
- Did anything else change, better or worse?
- Did length or cost change noticeably?

Use blind comparison when you can: show a reviewer two outputs without saying which used the edit. When there is no reviewer, compare against a written checklist made in step 1, before seeing the edited outputs.

### 4. Compose
Build the new version from the edits that fixed their flaw without regressions. Where two edits conflict, keep the one with clearer evidence. Run all tasks once more on the composed version. If it is worse than the best single edit, drop the weakest edit and re-run.

### 5. Record
Append to `LESSONS.md`:
- Edits adopted, with the evidence (task, before, after).
- Edits rejected, with the reason.
- Any pattern across runs ("loosening the format rule always made outputs longer").

Only write lessons the evidence supports. A guess goes in a separate "hypotheses" list.

### 6. Hand back
Give the user: the diff, the lessons added, the tasks used, and what is still weak. They decide whether to adopt it. Do not overwrite the original silently. Keep the previous version.

## Stop rules
- Stop when a full pass produces no adopted edits.
- Stop after three rounds in one sitting. Report what is left.
- Stop and ask when the tasks do not represent real use, when two reviewers would disagree on what "better" means, or when an edit touches safety or approval behavior.

## Checks before handing back
- Every adopted edit has a quoted before and after.
- The new version is not longer than the old one unless the added lines each fix a recorded flaw.
- The lessons file reads cleanly to someone who was not here.
- The user can revert in one step.

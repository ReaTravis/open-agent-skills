---
name: switchyard-context
description: Creates or trims the short project context file that every Switchyard skill reads, with stack, commands, conventions and hard rules. Use when starting Switchyard in a repository, when a reviewer or builder keeps repeating the same mistake, or when the context file has grown past about 120 lines.
---

# Switchyard context

One file, `.switchyard/context.md`, holds what every skill needs to know about the repository. Its job is to be short enough that nobody skips it.

## Entry
A repository exists and the person wants Switchyard in it. Nothing upstream is required.

## Steps
1. Read the manifest, the lockfile, the README, the CI config and the test setup. Do not read source files yet.
2. Fill `templates/context.md` from what you found. Every line must be something you verified: a command you ran, a file you read.
3. Mark anything you could not verify as [confirm: person].
4. Cap the file at 120 lines. If it is longer, move detail into a linked file and keep one line here.
5. When invoked to trim, remove lines no skill has used, and ask before removing a hard rule.
6. If the wiki exists, file the verified commands and hard rules into a short wiki page so context packs can point to it.

## Checkpoint
Show the file and the [confirm] items. The person approves or edits.

## Checkpoint protocol
Stop here and show the person: what changed since the last checkpoint, the decisions only they can make, every assumption tagged [confirm], and the exit checklist with its result. They can:
- approve: they set `status: approved` and fill `approved_by` and `approved_on`. You never set approved yourself.
- steer: they comment, you revise, `rev` goes up by one, and you stop at the checkpoint again.
- override: they state the decision. Record it as "overridden by <name>" in the handoff block and continue from it.
- take over: they edit the artifact or do the step by hand. Re-run the entry gate on their version, then continue.

## Exit checklist
1. Install, build, test and lint commands each have a verified command or a [confirm] tag.
2. Hard rules (things never to do in this repository) are listed as one line each.
3. The file is 120 lines or fewer.

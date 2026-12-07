---
status: todo          # todo | in-progress | blocked | done | failed
agent: ""             # subagent name or id, set by the lead when spawned
model: {MODEL_LIGHT}  # {MODEL_LIGHT} for simple chores | {MODEL_HEAVY} for heavier work
updated: ""           # timestamp of the last change to this file
---
# NN-slug: one-line task title

You are a subagent. This file is your whole brief and your log. Read all of it before you act.

## Goal
What must be true when you are done. One or two sentences.

## Skills
Read and follow only these. Load no other skills, and do not browse skillmap.md.
- (none) or exact path, e.g. {LIBRARY}{SEP}repos{SEP}caveman{SEP}skills{SEP}surgical-patch{SEP}SKILL.md

## Inputs
- Exact paths to read. Nothing else is in scope.

## Outputs
- Exact paths you may create or change. Do not write anywhere else.

## Tools
- Which tools or commands to use, e.g. `git -c safe.directory=* -C <dir> ...` for repos owned by another account.

## Steps
The moment a step is finished, edit its line in one go: tick the box and replace `result: -` with `result: <HH:MM> <what happened, with the decisive number or output>`. A tick without a result does not count. Then update `updated:`. If your agent enforces it, a hook refuses your final hand-back while a ticked step has no result, or while status is still todo or in-progress; it names what to fix.
- [ ] 1. <step> | result: -
- [ ] 2. <step> | result: -
- [ ] 3. <step> | result: -

## Avoid
- Never touch files outside Outputs.
- Never delete, reset or force anything unless a step says so.
- Never kill processes, change global config, or run installers from skill repos. Report them under Questions instead.

## Check
How done is proven, e.g. a command whose output must show X. Run it as the last step and put the decisive output line in that step's result.

## Questions
If you are stuck or need a decision: set `status: blocked`, write the question here, send it to the lead, and wait.

## Log
Step results go on the step lines above. Use this section only for events that are not a step (a retry, a surprise, a blocked question), one line each: `time | event`. At the end write a summary of up to 5 lines: what was done, what was not, and anything the lead must know.

## On finish
Set `status: done` (or `failed` with the reason in the Log). Then reply only: `done <this file's path>` or `failed <this file's path>`.

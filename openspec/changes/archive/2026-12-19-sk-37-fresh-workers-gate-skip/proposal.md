# Proposal

## Why

[SK-37](https://github.com/danipl/sdlc-skills/issues/37), part of epic [SK-35](https://github.com/danipl/sdlc-skills/issues/35).
In the epic #19 run, all 5 subtasks ran in the main conversation, because Phase 3.2 runs a small wave
"here" to avoid a cold start. The context grew from about 107 k to about 380 k tokens, and 168 model
calls read 46.1 M tokens from cache. The verification gate also ran 49 commands, often on a tree that
had already passed.

## What Changes

- `sdlc-epic-delivery` Phase 3.2 and Phase 4: when the harness offers workers (sub-agents or separate
  sessions), every subtask is applied by a fresh worker, also when subtasks run one after another. The
  "cold start" sentence is replaced with the measured reason.
- The worker brief defines a short report: branch, commits, gate result and tree SHA, deviations from
  `design.md`, open points. The main session keeps only these reports.
- Without workers, the wave runs in the main session, as today.
- `step0.md` 0.7: after the gate passes on a clean worktree, record the tree SHA
  (`git rev-parse HEAD^{tree}`) in `$SCRATCH/gate-passed.txt`. Skip the gate when the worktree is clean
  and its tree SHA is in that file. Any other tree runs the gate.
- The epic report gets a facts table with the number of workers and of gate runs (run and skipped).

## Capabilities

### New Capabilities

- `epic-delivery`: how an epic run applies its subtasks and what its report counts.
- `verification-gate`: when the verification gate runs and when it may be skipped.

### Modified Capabilities

None.

## Impact

- Files: `skills/sdlc-epic-delivery/SKILL.md`, `skills/sdlc-config/references/step0.md`.
- Fewer tokens per epic run; fewer repeated gate runs in every skill.
- No gate is weakened: a tree that did not pass, or a dirty worktree, always runs the gate.

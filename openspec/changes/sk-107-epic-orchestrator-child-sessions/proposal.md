# Proposal: [SK-107] Run sdlc-epic-delivery as an orchestrator with fresh child sessions per subtask

## Why

Today `sdlc-epic-delivery` runs Phase 1 investigation and sequential Phase 4 subtasks inside the main session (`skills/sdlc-epic-delivery/references/waves-and-reports.md:14,69`). It only spawns worktree subagents when a wave has 2 or more independent subtasks, and still keeps one subtask in the main session. On multi-subtask epics, this fills the main session context with investigation logs, diffs, and test output. Rigid wave barriers also stall fast dependency streams while waiting for slower unrelated subtasks.

## What Changes

- Update `skills/sdlc-epic-delivery/SKILL.md` (at most 200 lines) and `skills/sdlc-epic-delivery/references/waves-and-reports.md` to define orchestrator mode whenever the agent harness supports spawning child sessions:
  - Delegate Phase 1 per-subtask investigation (read-only codebase, spec, drift, and dependency discovery) to parallel child sessions (no worktrees required).
  - Delegate Phase 4 per-subtask implementation (applying the accepted OpenSpec change, running the verification gate, and committing locally) to a fresh child session per subtask.
  - Replace rigid wave-barrier scheduling with dependency-stream (DAG) scheduling so each stream advances once its parent subtask passes verification, using isolated worktrees for parallel sessions, serialized fresh child sessions when worktrees are unavailable, and single-session fallback when child sessions are unavailable.
  - Keep Phase 0 resume, Phase 1 synthesis and stream planning, Phase 2 upfront clarification, Phase 3 OpenSpec proposals and `plan.approve`, Phase 4 branch integration/archiving/single-publisher publishing, and Phase 5 reporting in the orchestrator.
  - Define concurrent failure holdback: stop launching new subtasks, let in-flight child sessions finish and commit locally, hold all publishing, and report `BLOCKED` or `FAILED` in Phase 5.
  - Define unexpected `single_pr` merge conflict handling: orchestrator resolves trivial non-behavioral conflicts and re-verifies; behavioral or persistent conflicts trigger failure holdback.
- Update `docs/skills/sdlc-epic-delivery.md` and paired catalog entries in `README.md` (`## Skills`) and `skills/sdlc-config/SKILL.md` (`## Skill family`).
- Add a new eval scenario in `test/evals/scenarios/` covering orchestrator delegation and stream scheduling while preserving existing `epic-delivery-*` eval scenarios.

## Out of Scope

- Delegating Phase 3 OpenSpec proposal authoring to child sessions.
- Adding concurrency cap or toggle keys to `.agents/sdlc.yaml` or `skills/sdlc-config/scripts/sdlc_config.py`.
- Vendor-specific or harness-specific tool names inside skill files.
- Changing single-ticket `sdlc-ticket-kickoff` or PR publishing topologies (`single_pr`, `stacked_prs`, `direct`).

## Drift Reconciliation

- Ticket SK-107 names `docs/sdlc-epic-delivery.md`; the actual file in the repository is `docs/skills/sdlc-epic-delivery.md`. This plan updates `docs/skills/sdlc-epic-delivery.md`.
- `openspec/changes/sk-82-epic-delivery-at-once` is completed but unarchived, so `openspec/specs/epic-delivery/spec.md` does not exist on `main` yet. This change writes `ADDED Requirements` under `specs/epic-delivery/spec.md` so it merges cleanly regardless of archive order.

## Capabilities

### New Capabilities

- `epic-delivery`: Orchestrator-led multi-session execution, Phase 1 and Phase 4 child-session delegation, dependency-stream scheduling, worktree/single-session fallbacks, concurrent failure holdback, and `single_pr` merge conflict handling.

### Modified Capabilities

- None

## Impact

- Ticket: [SK-107](https://github.com/danipl/sdlc-skills/issues/107)
- Skills (`SKILL`): `skills/sdlc-epic-delivery/SKILL.md`, `skills/sdlc-epic-delivery/references/waves-and-reports.md`, `skills/sdlc-config/SKILL.md` (`## Skill family`)
- Docs (`DOCS`): `docs/skills/sdlc-epic-delivery.md`, `README.md` (`## Skills`)
- Tests (`TEST`): `test/evals/scenarios/epic-delivery-orchestrator-streams.json`

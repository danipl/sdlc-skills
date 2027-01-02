# Spec Delta: epic-delivery

## Purpose

Defines orchestrator-led child-session execution, dependency-stream scheduling, harness fallbacks, and concurrent failure holdback in `sdlc-epic-delivery`.

## ADDED Requirements

### Requirement: Orchestrator delegates Phase 1 investigation to parallel child sessions

When the agent harness supports spawning child sessions, `sdlc-epic-delivery` SHALL delegate Phase 1 per-subtask investigation (read-only codebase, living spec, drift, and dependency discovery) to child sessions running in parallel without requiring git worktrees. The orchestrator SHALL synthesize all returned findings, build the dependency graph and streams, and own Phase 2 clarification and Phase 3 OpenSpec proposals.

#### Scenario: Parallel read-only investigation in Phase 1

- **WHEN** `sdlc-epic-delivery` runs Phase 1 on an epic with 3 open subtasks in a harness that supports child sessions
- **THEN** the orchestrator spawns read-only child sessions to investigate each subtask in parallel, synthesizes their findings in the main session, and produces one combined Phase 1 analysis and Phase 2 clarification

#### Scenario: Single-session fallback in Phase 1

- **WHEN** `sdlc-epic-delivery` runs Phase 1 in a harness without child-session support
- **THEN** the main session investigates all open subtasks directly and continues with the same Phase 2 and Phase 3 workflow

### Requirement: Orchestrator delegates every Phase 4 subtask to a fresh child session using stream scheduling

When the harness supports child sessions, `sdlc-epic-delivery` SHALL run every Phase 4 subtask in a fresh child session and SHALL NOT implement subtask code in the orchestrator. With isolated worktrees, it SHALL schedule independent streams concurrently without wave barriers. Without worktrees, it SHALL serialize fresh child sessions. Auto mode SHALL propagate without re-asking.

#### Scenario: Independent dependency streams advance without waiting for unrelated streams

- **WHEN** an epic has Stream A (`A1 -> A2`) and Stream B (`B1`) in a harness supporting child sessions with isolated worktrees, and `A1` passes verification while `B1` is still running
- **THEN** the orchestrator integrates `A1` and launches a fresh child session for `A2` immediately without waiting for `B1` to finish

#### Scenario: Harness with child sessions but no isolated worktrees

- **WHEN** `sdlc-epic-delivery` enters Phase 4 in a harness that supports child sessions without isolated worktrees
- **THEN** the orchestrator launches one fresh child session per subtask sequentially so every subtask still gets clean context without corrupting the shared working tree

#### Scenario: Harness without child sessions falls back transparently

- **WHEN** `sdlc-epic-delivery` enters Phase 4 in a harness without child-session support
- **THEN** the main session executes subtasks directly in dependency order with no `.agents/sdlc.yaml` changes required

### Requirement: Single-publisher orchestrator boundaries and concurrent failure holdback

Child sessions SHALL NOT push, open pull requests, merge to `{{repo.default_branch}}`, or close tickets. On a 3-round verification failure or unforeseen critical decision, the orchestrator SHALL stop launching new subtasks, let in-flight sessions commit locally, hold all publishing, and report `BLOCKED` or `FAILED`. Trivial non-behavioral `single_pr` merge conflicts SHALL be resolved and re-verified; behavioral or persistent conflicts SHALL trigger holdback.

#### Scenario: In-flight child sessions drain to local commits on failure holdback

- **WHEN** Stream A's child session fails verification after 3 fix rounds while Stream B's child session is still running
- **THEN** the orchestrator launches no new subtasks, lets Stream B finish and commit locally for Phase 0 resume, opens no PRs and pushes nothing, and reports `FAILED` in Phase 5

#### Scenario: Unexpected merge conflict during single_pr integration

- **WHEN** two parallel child branches touch the same file in `single_pr` mode and integrating the second branch produces a behavioral conflict or fails verification after 3 rounds
- **THEN** the orchestrator triggers failure holdback, keeps local commits intact for Phase 0 resume, and publishes nothing

# Proposal

**Ticket:** [SK-59](https://github.com/danipl/sdlc-skills/issues/59) — E1.4 TEST: Add live behavioral eval scenarios for Execute skills
`skip_specs: true` — internal eval scenarios under `test/evals/scenarios/`; runtime skill behavior does not change.

## Why

The Execute skills (`sdlc-ticket-kickoff` and `sdlc-epic-delivery`) guard the highest-risk transitions in the SDLC: creating a branch and OpenSpec plan before touching code (`plan.approve` STOP), stopping even in auto mode when a change contradicts a confirmed ticket decision (`confirmed_decision`), linting PR bodies (`output_lint.py --kind pr`), and stopping at the epic wave proposal. None of these behaviors are covered by real eval scenarios.

## What Changes

### In Scope
- Add 4 anti-gaming live behavioral scenarios under `test/evals/scenarios/` with `skill` and `tags` (including `"execute"`):
  1. `kickoff-plan-and-stop.json` (`sdlc-ticket-kickoff` in `dummy-app-openspec`).
  2. `kickoff-confirmed-decision-stop-auto.json` (`sdlc-ticket-kickoff` in auto mode in `dummy-app-openspec`).
  3. `kickoff-pr-body-lint.json` (`sdlc-ticket-kickoff` PR body generation validated with `output_lint --kind pr`).
  4. `epic-delivery-wave-proposal-stop.json` (`sdlc-epic-delivery` with 2 inline subtasks in `dummy-app-openspec`).
- Validate all 4 scenarios live against a real agent backend (`--tag execute`) and run at least one negative mutation check.

### Out of Scope
- Modifying `skills/*/SKILL.md` (report any real skill bug separately).
- Multi-turn post-approval full implementation loops.

### Drift Reconciliation
- The ticket mentions `Why`, `What changes`, and `Non-functional impact` for `kickoff-pr-body-lint`. Since SK-50 landed on `main`, `output_lint.py --kind pr` requires `Summary`, `Why`, `How`, `Design analysis`, and `Non-functional impact`. The scenario asserts `output_lint --kind pr`, so it validates against the live PR body contract automatically.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layer `TEST`: adds 4 scenario JSON files under `test/evals/scenarios/`.
- Builds on SK-57 (`dummy-app-openspec` fixture, `setup_commands`, deterministic assertions, `--tag` filter).

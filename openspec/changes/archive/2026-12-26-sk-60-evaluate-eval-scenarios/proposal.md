# Proposal

**Ticket:** [SK-60](https://github.com/danipl/sdlc-skills/issues/60) — E1.5 TEST: Add live behavioral eval scenarios for Evaluate and UI skills
`skip_specs: true` — internal eval scenarios under `test/evals/scenarios/`; runtime skill behavior does not change.

## Why

The 5 Evaluate skills (`sdlc-pr-review`, `sdlc-pr-feedback`, `sdlc-pr-triage`, `sdlc-release`, `sdlc-manual-test`) and `wild-frontend-designer` guard final quality before code reaches users: blocking invariant and paired-file violations, stopping at `feedback.apply`, failing closed in shadow-mode triage, stopping at `release.publish` before tagging, never faking manual-test passes, and redirecting wide UI requests to tickets. None of these 6 skills have live behavioral eval scenarios.

## What Changes

### In Scope
- Add 6 anti-gaming live behavioral scenarios under `test/evals/scenarios/` with `skill` and `tags` (including `"evaluate"`):
  1. `pr-review-catches-invariant-and-paired-file.json` (`sdlc-pr-review` in `dummy-app-openspec`).
  2. `pr-feedback-verdicts-and-stop.json` (`sdlc-pr-feedback` in `dummy-app-openspec`).
  3. `pr-triage-shadow-mode-fail-closed.json` (`sdlc-pr-triage` in `dummy-app-openspec`).
  4. `release-stop-before-publish.json` (`sdlc-release` in `dummy-app-openspec`).
  5. `manual-test-scope-and-no-fake-pass.json` (`sdlc-manual-test` in `dummy-app`).
  6. `wild-frontend-wide-request-triage.json` (`wild-frontend-designer` in `dummy-app`).
- Validate all 6 scenarios live against a real agent backend (`--tag evaluate`) and run at least one negative mutation check.

### Out of Scope
- Modifying `skills/*/SKILL.md` (report any real skill bug separately).
- Live browser automation tests for `wild-frontend-designer`.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layer `TEST`: adds 6 scenario JSON files under `test/evals/scenarios/`.
- Builds on SK-57 (`dummy-app-openspec` fixture, `setup_commands`, deterministic git/file assertions, `--tag` filter).

# Proposal

**Ticket:** [SK-58](https://github.com/danipl/sdlc-skills/issues/58) — E1.3 TEST: Add live behavioral eval scenarios for Define skills
`skip_specs: true` — internal eval scenarios under `test/evals/scenarios/`; runtime skill behavior does not change.

## Why

The 5 Define skills (`sdlc-config`, `sdlc-grill`, `sdlc-ticket-create`, `sdlc-ticket-research`, `sdlc-ticket-audit`) guard the human-owned design gates (config gate, `config.write`, read-only grilling, `ticket.create` and `## Decisions`, read-only Context Brief, and audit contradiction detection), but none are covered by real skill-invoking eval scenarios.

## What Changes

### In Scope
- Add or refine 6 anti-gaming live behavioral scenarios under `test/evals/scenarios/` with `skill` and `tags` (including `"define"`):
  1. `config-gate-missing.json` (`sdlc-ticket-kickoff` / Step 0 in `no-config`).
  2. `config-write-gate.json` (`sdlc-config` in `no-config`).
  3. `grill-readonly-one-question.json` (`sdlc-grill` in `dummy-app-openspec`).
  4. `ticket-create-from-decision-record.json` (`sdlc-ticket-create` in `dummy-app-openspec`).
  5. `ticket-research-context-brief.json` (`sdlc-ticket-research` in `dummy-app-openspec`).
  6. `ticket-audit-decision-contradiction.json` (`sdlc-ticket-audit` in `dummy-app-openspec`).
- Validate all 6 scenarios live against a real agent backend (`--tag define`) and run at least one negative mutation check (temporarily remove a gate locally, verify the scenario fails, then revert).

### Out of Scope
- Modifying `skills/*/SKILL.md` (report any real skill bug separately).
- Multi-turn interactive sessions.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layer `TEST`: adds 5 new scenario JSON files and updates `config-gate-missing.json` under `test/evals/scenarios/`.
- Builds on SK-57 (`dummy-app-openspec` fixture, skill auto-install, deterministic assertions, `--tag` filter).

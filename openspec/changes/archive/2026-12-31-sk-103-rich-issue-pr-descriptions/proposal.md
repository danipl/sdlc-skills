# Proposal: SK-103 Rich Issue and PR Descriptions

## Why

Ticket: [SK-103](https://github.com/danipl/sdlc-skills/issues/103) (Part of [SK-102](https://github.com/danipl/sdlc-skills/issues/102)).

Issues and pull requests created by the SDLC skills often come out thin in real repositories:
- `sdlc-ticket-create` only templates `Problem`, `Goal`, `Scope`, `Out of Scope`, `Dependencies`, optional `Decisions`, and `Definition of Done`, and only runs `output_lint.py --kind artifact`. Issues omit functional/non-functional requirements, technical context (invariants, interfaces, diagrams), and non-grill decisions.
- `integration-pr.md` gives only a one-line placeholder for `## Design analysis` and never instructs the agent to carry over diagrams, interface diffs, invariants, blast radius, and decisions from `design.md` and the ticket. `sdlc-epic-delivery` (`single_pr`) only asks to list subtasks, `output_lint.py --kind pr` passes 1-line sections, and `openspec/specs/pr-description/spec.md` is out of sync with the 6-section SK-50 layout.

## What Changes

- Expand `skills/sdlc-ticket-create/references/templates-and-reports.md` and `skills/sdlc-ticket-create/SKILL.md` with `## Functional & Non-Functional Requirements`, `## Technical Context`, and `## Decisions`, and run `output_lint.py --kind ticket` in the creation quality gate.
- Update `skills/sdlc-config/references/integration-pr.md`, `skills/sdlc-epic-delivery/references/waves-and-reports.md`, and `skills/sdlc-config/references/pr-body-example.md` to keep the 6-section PR layout while explicitly sourcing diagrams, interface diffs, invariants, key decisions, and blast radius from `design.md` and the ticket (including epic `single_pr`).
- Update `skills/sdlc-config/scripts/output_lint.py`: add `--kind ticket` and tighten `--kind pr` to require non-empty `How to review & test` and structured design evidence in non-`N/A` `Design analysis`.
- Update `test/python/test_output_lint.py` with unit tests for `--kind ticket` and tightened `--kind pr`.
- Sync `openspec/specs/pr-description/spec.md` to the 6-section layout plus tightened checks, and add `openspec/specs/ticket-description/spec.md`.

## Out of Scope

- Retroactively editing closed issues or merged PRs in downstream repositories.
- Splitting PR descriptions into more than 6 top-level headings.

## Capabilities

### New Capabilities

- `ticket-description`: Standard structure and mechanical linter (`output_lint.py --kind ticket`) for ticket bodies created by `sdlc-ticket-create`.

### Modified Capabilities

- `pr-description`: Sync living spec to the 6-section PR body layout, add sourcing of design context from `design.md` and ticket decisions, and tighten `output_lint.py --kind pr`.

## Impact

- `skills/sdlc-ticket-create/SKILL.md` and `skills/sdlc-ticket-create/references/templates-and-reports.md`
- `skills/sdlc-config/references/integration-pr.md`, `skills/sdlc-config/references/pr-body-example.md`, and `skills/sdlc-config/scripts/output_lint.py`
- `skills/sdlc-epic-delivery/references/waves-and-reports.md`
- `test/python/test_output_lint.py`
- `openspec/specs/pr-description/spec.md` and `openspec/specs/ticket-description/spec.md`

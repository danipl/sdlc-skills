# Proposal

## Why

[SK-86](https://github.com/danipl/sdlc-skills/issues/86) asks to shorten chat reports. Fixed templates currently print unused analysis sections as `N/A`, which adds text without adding information.

## What Changes

- Update global and skill chat-report instructions to omit optional analysis sections when they do not apply.
- Keep `TL;DR`, required facts, `Decisions`, and `Next step` or `Recommendation` in every chat report.
- Add a `report-format` delta spec and update focused report, design-check, and lint tests.
- Reconcile `design_check.py` report checks so optional Design Review sections can be omitted while critical reports keep required evidence.
- Add a Required/Optional Design Review facts marker to kickoff reports; missing or unknown markers default to required.
- Keep ticket and PR body formats unchanged.

### Out of Scope

- Auto-mode gate changes in SK-87 and AR-10/armarally.
- Triage reports posted to PRs and Context Brief artifact files; `triage_gate.py` and Context Brief templates stay unchanged.
- Ticket or PR body format changes and edits to active SK-50 or SK-31 changes.

### Drift Reconciliation

- Add the chat-report omission rule to this change's `report-format` delta instead of editing active SK-50 or SK-31 changes.
- Allow an omitted `Design Review` section when it does not apply, while keeping required report and gate checks.
- Leave existing PR specification drift for separate work.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `report-format`: Add requirements for shorter chat reports with omitted optional analysis sections while preserving required report content.

## Impact

- Affected layers: `SKILL`, `SCRIPT`, `TEST`, and `DOCS`.
- Chat report shape changes; ticket and PR body consumers remain compatible.
- No API, dependency, data, or UI changes. Step 0, approval gates, and verification remain active.

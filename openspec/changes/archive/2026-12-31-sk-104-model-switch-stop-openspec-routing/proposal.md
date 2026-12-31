# Proposal: SK-104 Pre-Implementation Model-Switch Stop and Full OpenSpec Skill Routing

## Why

Ticket: [SK-104](https://github.com/danipl/sdlc-skills/issues/104) (Part of [SK-102](https://github.com/danipl/sdlc-skills/issues/102)).

Two workflow gaps affect planning and OpenSpec execution across the SDLC skills:
1. `plan.approve` passes automatically in auto mode (`autonomy.md` section 2), and neither `sdlc-ticket-kickoff` Phase 5 nor `sdlc-epic-delivery` Phase 3 warns the user that the pause after `propose` and before `apply-change` is the right moment to switch models (for example, from a reasoning model to an implementation model).
2. `sdlc-ticket-kickoff` Phase 4 and `sdlc-epic-delivery` Phase 3 bypass `openspec-propose`, `sdlc-epic-delivery` Phase 4 omits `openspec-apply-change` and `openspec-archive-change`, and no skill references `openspec-verify-change` during verification or review.

## What Changes

- Update `skills/sdlc-config/references/autonomy.md` and `openspec/specs/autonomy/spec.md` so `plan.approve` always stops after `propose` and before `apply-change` (even in auto mode), with `plan.approve` marked `— always asks` in section 2 and listed in section 4 ("What auto mode never skips").
- Update `skills/sdlc-ticket-kickoff/SKILL.md`, `skills/sdlc-ticket-kickoff/references/kickoff-report.md`, `skills/sdlc-epic-delivery/SKILL.md`, and `skills/sdlc-epic-delivery/references/waves-and-reports.md` to enforce the mandatory pre-implementation stop in both manual and auto mode and display a clear model-switch warning.
- Update `skills/sdlc-config/references/openspec.md`, `skills/sdlc-grill/SKILL.md`, `skills/sdlc-ticket-kickoff/references/analyze-and-plan.md`, `skills/sdlc-ticket-kickoff/references/implement-and-close.md`, `skills/sdlc-epic-delivery/references/waves-and-reports.md`, `skills/sdlc-pr-review/SKILL.md`, `skills/sdlc-config/references/integration-pr.md`, and `skills/sdlc-config/references/integration-direct.md` to route matching phases through `openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-verify-change`, and `openspec-archive-change` when installed, keeping the CLI fallback in `openspec.md`.

## Out of Scope

- Automatically installing `openspec-verify-change` in downstream projects.
- Changing any other routine gate in `autonomy.md` or changing `autonomy.auto_mode` default (`false`).
- Editing `AGENTS.md` (already delegates routine gate behavior to `autonomy.md` section 2).

## Capabilities

### New Capabilities

- `openspec-routing`: Routing of OpenSpec lifecycle stages across SDLC skills to companion skills (`openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-verify-change`, `openspec-archive-change`) with CLI fallback.

### Modified Capabilities

- `autonomy`: Make `plan.approve` a never-skipped stop (even in auto mode) with an explicit model-switch warning before implementation starts.

## Impact

- `skills/sdlc-config/references/autonomy.md`, `skills/sdlc-config/references/openspec.md`, `skills/sdlc-config/references/integration-pr.md`, `skills/sdlc-config/references/integration-direct.md`
- `skills/sdlc-ticket-kickoff/SKILL.md` and its references (`analyze-and-plan.md`, `kickoff-report.md`, `implement-and-close.md`)
- `skills/sdlc-epic-delivery/SKILL.md` and `skills/sdlc-epic-delivery/references/waves-and-reports.md`
- `skills/sdlc-grill/SKILL.md`, `skills/sdlc-pr-review/SKILL.md`
- `openspec/specs/autonomy/spec.md` and `openspec/specs/openspec-routing/spec.md`

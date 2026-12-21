# Proposal

**Ticket:** [SK-51](https://github.com/danipl/sdlc-skills/issues/51) — Remove AI Agent Prompt from SDLC skills
`skip_specs: true` — no living spec under `openspec/specs/` defines `AI Agent Prompt`.

## Why

Several SDLC skills still generate, require, or audit an `## AI Agent Prompt` fenced block at the end of tickets and review reports. Those prompt blocks add noise to tickets and reviews and are no longer needed by the workflow.

## What Changes

### In Scope
- Delete `skills/sdlc-config/references/ai-agent-prompt.md`.
- Remove all `AI Agent Prompt` and `ai-agent-prompt.md` references, templates, checklist items, and quality-gate rules from:
  - `skills/sdlc-config/SKILL.md` (frontmatter description and shared references table).
  - `skills/sdlc-ticket-create/SKILL.md` (description, confirmation fields, body template, format note, quality gate, and single/epic report templates).
  - `skills/sdlc-ticket-kickoff/SKILL.md` (Phase 3 step 1 and alignment table row — silently ignore extra trailing sections on legacy tickets without naming the removed block).
  - `skills/sdlc-pr-review/SKILL.md` (description, metadata workflow, and full-review output instruction).
  - `skills/sdlc-ticket-audit/SKILL.md` (UPDATE criteria, consistency checks table, report consistency table, and UPDATE apply step).
  - `skills/wild-frontend-designer/SKILL.md` (Phase 3 umbrella ticket body checklist).

### Out of Scope
- Editing existing open or closed issues in trackers to strip old `## AI Agent Prompt` blocks.
- Changing PR description rules (tracked in a separate ticket).

### Drift Reconciliation
- The ticket locates `sdlc-ticket-kickoff`'s `## AI Agent Prompt` reference in Phase 1. In the current file (`skills/sdlc-ticket-kickoff/SKILL.md`), the requirement to extract `## AI Agent Prompt` is in Phase 3 step 1 (lines 186–187), and the Phase 3 alignment table includes `Ticket prompt usable as-is` (line 207). This plan removes both from Phase 3 and notes that extra trailing sections in older tickets are ignored, keeping zero literal `AI Agent Prompt` references under `skills/`.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layer `SKILL`: 1 reference file deleted, 6 `SKILL.md` files updated under `skills/`.
- No changes to scripts, CLI, tests, CI workflows, paired files (`README.md` `## Skills` / `skills/sdlc-config/SKILL.md` `## Skill family`), or living specs.

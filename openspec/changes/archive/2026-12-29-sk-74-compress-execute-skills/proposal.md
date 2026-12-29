# Proposal

**Ticket:** [SK-74](https://github.com/danipl/sdlc-skills/issues/74) — C1.4 SKILL: Compress and route Execute skills (`epic-delivery`, `wild-frontend-designer`)
`skip_specs: true` — internal skill wording and reference splitting; execution workflows and gates stay unchanged.

## Why

The remaining 2 Execute skills—`sdlc-epic-delivery` (356 lines, 1,016-char description) and `wild-frontend-designer` (266 lines, 1,493-char description, over the 1,024-char Agent Skills limit)—still carry verbose prose, Mermaid diagrams, and monolithic multi-phase instructions.

## What Changes

### In Scope
- Compress and route these 2 skills to `<=200` lines each with frontmatter descriptions `<=500` chars:
  - `skills/sdlc-epic-delivery/SKILL.md` (preserve `output_lint.py --kind pr`, Step 0, gates, resume table; split proposal/wave/report templates into `references/`).
  - `skills/wild-frontend-designer/SKILL.md` (preserve Step 0, triage, gates, promotion, close-out; split loop/promotion/close-out details into `references/`).
- Remove both skills from `SKILL_LINES_BASELINE` and `wild-frontend-designer` from `DESCRIPTION_BASELINE` in `test/check_skills.py`.

### Out of Scope
- Define and Evaluate skills (handled in SK-73 and SK-75).
- Changing helper scripts under `skills/*/scripts/`.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layers `SKILL`, `TEST`: updates `skills/sdlc-epic-delivery/SKILL.md` and `skills/wild-frontend-designer/SKILL.md`, adds skill-local `references/*.md`, and updates `test/check_skills.py`.
- Builds on SK-71, SK-72, and SK-73.

# Proposal

**Ticket:** [SK-73](https://github.com/danipl/sdlc-skills/issues/73) — C1.3 SKILL: Compress and route Define skills (`config`, `grill`, `ticket-create`, `research`, `audit`)
`skip_specs: true` — internal skill wording and reference splitting; Define workflows and output formats stay unchanged.

## Why

The 5 Define skills (`sdlc-config` 299 lines, `sdlc-grill` 253 lines, `sdlc-ticket-create` 264 lines, `sdlc-ticket-research` 320 lines, `sdlc-ticket-audit` 443 lines) total 1,579 lines and still use verbose prose, Mermaid diagrams, and oversized frontmatter descriptions (`sdlc-config` is 1,070 chars).

## What Changes

### In Scope
- Compress and route these 5 skills to `<=200` lines each with frontmatter descriptions `<=500` chars (moving large checklists, templates, or phase details into each skill's `references/` folder where needed):
  - `skills/sdlc-config/SKILL.md` (keeping paired section `## Skill family` in sync with `README.md` `## Skills`)
  - `skills/sdlc-grill/SKILL.md`
  - `skills/sdlc-ticket-create/SKILL.md`
  - `skills/sdlc-ticket-research/SKILL.md`
  - `skills/sdlc-ticket-audit/SKILL.md` (preserving `ticket-decisions.md` reference)
- Remove all 5 skills from `SKILL_LINES_BASELINE` and `sdlc-config` from `DESCRIPTION_BASELINE` in `test/check_skills.py`.

### Out of Scope
- Execute and Evaluate skills (handled in SK-74 and SK-75).
- Changing `skills/sdlc-config/scripts/*.py` behavior.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layers `SKILL`, `TEST`: updates the 5 Define `SKILL.md` files, adds skill-local `references/*.md` files where split, and updates `test/check_skills.py`.
- Builds on SK-71 and SK-72.

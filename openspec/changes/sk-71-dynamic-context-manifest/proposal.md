# Proposal

**Ticket:** [SK-71](https://github.com/danipl/sdlc-skills/issues/71) — C1.1 SCRIPT: Add dynamic context manifest to `sdlc_config.py`, slim Step 0, and add `check_skills.py` size budgets
`skip_specs: true` — internal routing script, shared references, contributor rule, and static checks; runtime output specs (`pr-description`, `report-format`, `ticket-decisions`) do not change.

## Why

Every `sdlc-*` skill runs Step 0 (`skills/sdlc-config/references/step0.md`), which eagerly loads 8 shared reference files (~11.9k tokens on a typical GitHub + OpenSpec project). Many skills do not need `code-host.md`, `openspec.md`, `autonomy.md`, or both `pr` and `direct` sections of `integration.md`. In addition, `AGENTS.md` has no authoring rule for agent-first compact skills, and `test/check_skills.py` allows 500-line `SKILL.md` files with no size ratchet.

## What Changes

### In Scope
- Extend `skills/sdlc-config/scripts/sdlc_config.py ready --skill <name>` to emit a compact dynamic context manifest (`LOAD:` lines) listing only the reference files needed for that skill and `.agents/sdlc.yaml`:
  - Include `principles.md` and `output-standard.md` when needed, plus only the active tracker adapter (`tracker-<type>.md`, none when `tracker.type: none`).
  - Include `code-host.md` only for skills that touch PRs or releases.
  - Include `openspec.md` only when `openspec.enabled` is true and the skill uses OpenSpec.
  - Include `autonomy.md` only when `autonomy.auto_mode` is true or the skill guards auto-mode gates that need the table.
  - Include `integration-pr.md` or `integration-direct.md` (not both) based on `repo.integration`, only for skills that land branches.
- Split `skills/sdlc-config/references/integration.md` into `integration-pr.md` and `integration-direct.md`, keeping `integration.md` as a short pointer so existing links stay valid until skills migrate.
- Compress `skills/sdlc-config/references/step0.md` to drive reference loading from the `sdlc_config.py ready --skill <name>` manifest.
- Add a compact agent-first skill authoring rule to `AGENTS.md` (`SKILL.md` router `<=200` lines, phase/adapter details in `references/`, no Mermaid diagrams in `SKILL.md`).
- Update `test/check_skills.py`: lower `MAX_SKILL_LINES` to `200` with a temporary `SKILL_LINES_BASELINE` ratchet dict for unmigrated skills, warn on frontmatter descriptions over `500` chars (keeping the `1,024` hard cap), and print total skill byte and token stats.
- Add unit tests in `test/python/` covering `sdlc_config.py ready` manifest output across skills and configs, plus `test/check_skills.py` baseline ratchet behavior.

### Out of Scope
- Rewriting the 13 individual `SKILL.md` files (handled in SK-72 through SK-75).
- Removing `DESCRIPTION_BASELINE` (handled in SK-75 after descriptions are trimmed).
- Changing `.agents/sdlc.yaml` schema or `output_lint.py` rules.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layers `SCRIPT`, `SKILL`, `TEST`, `DOCS`: updates `skills/sdlc-config/scripts/sdlc_config.py`, `skills/sdlc-config/references/step0.md`, `skills/sdlc-config/references/integration.md` (+ new `integration-pr.md` and `integration-direct.md`), `AGENTS.md`, `test/check_skills.py`, `test/python/test_sdlc_config.py`, and `test/python/test_check_skills.py`.
- Backward compatible: `sdlc_config.py ready` preserves existing `OK`, `NOT_READY`, `WARN`, and `RESULT READY|NOT_READY` lines, adding `LOAD:` lines only when ready.

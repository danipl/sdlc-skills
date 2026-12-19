# Proposal

skip_specs: true — repository setup only. No skill behavior changes, so there are no delta specs.

## Why

[SK-20](https://github.com/danipl/sdlc-skills/issues/20), part of epic [SK-19](https://github.com/danipl/sdlc-skills/issues/19).
The repository ships skills that say "define the question before code", but it does not use them on
itself. It has no `AGENTS.md`, no OpenSpec root, and `.agents/sdlc.yaml` is not committed. Every later
subtask of the epic needs these files to run ticket, kickoff, review, and triage at full strength.

## What Changes

- New `AGENTS.md`: the vision in three lines (Define, Execute, Evaluate) and the contributor rules
  moved from the README "Contributing" section.
- New `CLAUDE.md` with only `@AGENTS.md`.
- New OpenSpec root `openspec/` (`config.yaml`, `specs/`, `changes/`), created with `openspec init`.
- `.agents/sdlc.yaml` is committed. Two edits: the stale comment on `openspec.enabled` is removed,
  and a `triage` section turns PR triage on in shadow mode (`enabled: true`, `auto_merge: false`).
- `.gitignore` ignores the installed skill copies `.agents/skills/` and `.claude/skills/`.
- README "Contributing" points to `AGENTS.md` instead of repeating the rules.
- `test/python/test_check_skills.py` copies `AGENTS.md` into its temporary root, so the README link check keeps passing.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

- Files: `AGENTS.md`, `CLAUDE.md`, `openspec/`, `.agents/sdlc.yaml`, `.gitignore`, `README.md`, `test/python/test_check_skills.py`.
- Every sdlc skill run in this repository now finds project rules, an OpenSpec root, and triage rules.
- Out of scope: `docs/VISION.md` and the README top ([SK-21](https://github.com/danipl/sdlc-skills/issues/21)), and any skill change.

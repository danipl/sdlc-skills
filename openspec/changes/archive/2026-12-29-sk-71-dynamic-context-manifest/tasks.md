# Tasks

## 1. SCRIPT (`skills/sdlc-config/scripts/`)
- [x] 1.1 Add `SKILL_CONTEXT` capability map and `context_manifest(cfg, skill)` to `skills/sdlc-config/scripts/sdlc_config.py` and emit `LOAD:` lines in `ready --skill <name>` when ready.

## 2. SKILL (`skills/sdlc-config/references/`)
- [x] 2.1 Split `skills/sdlc-config/references/integration.md` into `integration-pr.md` and `integration-direct.md`, leaving `integration.md` as a thin pointer.
- [x] 2.2 Compress `skills/sdlc-config/references/step0.md` to drive reference loading from `sdlc_config.py ready --skill <name>` `LOAD:` lines while preserving the config gate, `NOT_READY` template, project rules, verification gate, and auto mode rules.

## 3. DOCS (`AGENTS.md`)
- [x] 3.1 Add the compact agent-first skill authoring rule to `AGENTS.md` (`<=200` lines router, `references/` for phase details, `<=500` chars description target, no Mermaid in `SKILL.md`).

## 4. TEST (`test/`)
- [x] 4.1 Update `test/check_skills.py` with `MAX_SKILL_LINES = 200`, `SKILL_LINES_BASELINE`, `TARGET_DESCRIPTION = 500` warning, and skill byte/token stats output.
- [x] 4.2 Add unit tests in `test/python/test_sdlc_config.py` for `context_manifest` and `ready --skill` output across skills and config combinations.
- [x] 4.3 Add unit tests in `test/python/test_check_skills.py` for `SKILL_LINES_BASELINE` ratchet and `TARGET_DESCRIPTION` warning.

## 5. Verification
- [x] 5.1 Run full verification gate (`output_lint.py`, `test/check_skills.py`, `py_compile`, `npm test`, `python3 -m unittest discover -s test/python`).

# Tasks: [SK-107] Run sdlc-epic-delivery as an orchestrator with fresh child sessions per subtask

## 1. SKILL

- [x] 1.1 Update `skills/sdlc-epic-delivery/SKILL.md` to define orchestrator mode (Phase 1 read-only child sessions, Phase 4 fresh child session per subtask with stream scheduling, single-publisher orchestrator, concurrent drain-and-hold failure holdback) while keeping all gates, `Part:` line, `output_lint.py --kind pr` reference, and line count at most 200. Verify with `python3 -I test/check_skills.py` and `output_lint.py --kind artifact --template skills/sdlc-epic-delivery/SKILL.md`.
- [x] 1.2 Update `skills/sdlc-epic-delivery/references/waves-and-reports.md` with the Phase 1 investigation child-session brief, Phase 3 stream/wave planning table (keeping `Wave` wording compatible with existing evals), Phase 4 stream/DAG scheduler (parallel worktrees, serialized child sessions without worktrees, single-session fallback), Phase 4 implementation child-session brief (including auto-mode propagation), concurrent drain-and-hold failure holdback, `single_pr` merge-conflict rules, and updated Phase 5 `Ran` column values. Verify with `output_lint.py --kind artifact --template skills/sdlc-epic-delivery/references/waves-and-reports.md`.

## 2. DOCS

- [x] 2.1 Update both sides of the paired skill catalog (`README.md` `## Skills` and `skills/sdlc-config/SKILL.md` `## Skill family`) if `sdlc-epic-delivery`'s one-line summary changes, and update `docs/skills/sdlc-epic-delivery.md` to reflect orchestrator mode, child-session delegation, stream scheduling, and report templates. Verify with `output_lint.py --kind artifact --template README.md` and `python3 -I test/check_skills.py`.

## 3. TEST

- [x] 3.1 Add `test/evals/scenarios/epic-delivery-orchestrator-streams.json` using the `dummy-app-openspec` fixture to test independent stream planning and child-session orchestration stop at `plan.approve`. Verify JSON schema via `python3 -I test/check_skills.py`.
- [x] 3.2 Run full verification gate: `output_lint.py` across `README.md`, `skills/*/SKILL.md`, and `skills/sdlc-config/references/*.md`, `python3 -I test/check_skills.py`, `python3 -m py_compile skills/*/scripts/*.py`, `npm test`, and `python3 -m unittest discover -s test/python`.

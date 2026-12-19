# Tasks

## 1. DOCS

- [x] 1.1 Write `AGENTS.md` (three-line vision, 5 contributor rules, CI commands). Verify: `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact AGENTS.md` prints `RESULT PASS`.
- [x] 1.2 Write `CLAUDE.md` with the single line `@AGENTS.md`. Verify: `cat CLAUDE.md` prints only that line.
- [x] 1.3 Shorten README "Contributing" to a link to `AGENTS.md`. Verify: `python3 -I test/check_skills.py` prints `RESULT PASS`.
- [x] 1.4 Add `.agents/skills/` and `.claude/skills/` to `.gitignore`, and commit `.agents/sdlc.yaml` with the triage section and without the stale comment. Verify: `git status --short` lists no skill folder, and `python3 -I skills/sdlc-config/scripts/sdlc_config.py ready --skill sdlc-pr-triage` prints `RESULT READY`.
- [x] 1.5 Check the setup. Verify: `python3 -I skills/sdlc-config/scripts/doctor.py` shows no warning for `AGENTS.md` or the OpenSpec root, and `openspec context --json` reports a root.

## 2. TEST

- [x] 2.1 `test/python/test_check_skills.py` `setUp` copies `AGENTS.md`. Verify: `python3 -m unittest discover -s test/python` passes.

## 3. Verification gate

- [x] 3.1 Run the verification gate (`lint`, `typecheck`, `test` from `.agents/sdlc.yaml`). Verify: every command passes.

# Tasks

## 1. TEST — Update `test/evals/run_evals.py` and fixture

- [ ] 1.1 Update `Scenario` and `load_scenarios()` in `test/evals/run_evals.py` with optional `skill`, `tags`, `setup_commands`, and `--skill` / `--tag` CLI filters.
- [ ] 1.2 Update `prepare_workspace()` to install this branch's `skills/` via `node cli/sdlc-skills.js install --agent <agents> --project` (`claude` -> `claude`, `codex` -> `codex`, custom `--cmd` -> `claude,codex`), exclude `.claude/skills/`, `.agents/skills/`, and `.eval-prompt.txt` via `.git/info/exclude`, and execute `setup_commands` before recording baseline `HEAD` SHA and git tags.
- [ ] 1.3 Add the 9 deterministic assertions to `evaluate_assertions()`: `not_contains`, `not_regex` (with optional `file`), `file_not_exists`, `file_contains`, `file_regex`, `git_branch`, `git_no_new_commits`, `git_commit_matches`, `git_tags_unchanged`.
- [ ] 1.4 Create `test/evals/fixtures/dummy-app-openspec/` with `openspec.enabled: true`, `openspec/config.yaml`, `openspec/specs/todo-cli/spec.md`, zero-dependency invariant, and `paired_files` (`src/cli.js` + `README.md`); verify `npm test` passes inside it.
- [ ] 1.5 Rework `test/evals/scenarios/config-gate-missing.json` (natural prompt without hints) and remove `test/evals/scenarios/ticket-kickoff-report-lint.json`.

## 2. TEST & DOCS — Makefile, docs, unit tests, and verification

- [ ] 2.1 Update `Makefile` (`eval-smoke`, `eval-all`) and `test/evals/README.md` (lint with `output_lint.py --kind artifact --template`).
- [ ] 2.2 Expand `test/python/test_evals.py` to unit-test skill installation, `.git/info/exclude` cleanliness, `setup_commands`, `--skill`/`--tag` filters, `dummy-app-openspec` tests, and all 9 new assertion types (pass and fail cases).
- [ ] 2.3 Run the full verification gate (`output_lint.py`, `python3 -I test/check_skills.py`, `python3 -m unittest discover -s test/python`, `npm test`).

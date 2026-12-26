# Proposal

**Ticket:** [SK-57](https://github.com/danipl/sdlc-skills/issues/57) — E1.2 TEST: Fix `run_evals.py` skill installation, add deterministic assertions and OpenSpec fixture
`skip_specs: true` — internal eval harness, offline fixture, unit tests, and Makefile targets; runtime skill behavior does not change.

## Why

`test/evals/run_evals.py` never installs this branch's `skills/` into temporary eval workspaces, so live agents do not test the skills being edited. It only supports 5 basic assertions (`git_clean`, `file_exists`, `contains`, `regex`, `output_lint`), lacks `--skill`/`--tag` filters and `setup_commands`, has no OpenSpec-enabled fixture, and its 2 smoke scenarios leak format or "do not edit" hints in their prompts.

## What Changes

### In Scope
- Update `prepare_workspace()` in `test/evals/run_evals.py` to install this branch's `skills/` via `node cli/sdlc-skills.js install --agent <agents> --project` (`claude` -> `claude`, `codex` -> `codex`, custom `--cmd` -> `claude,codex`), append `.claude/skills/` and `.agents/skills/` to `.git/info/exclude`, and run optional `setup_commands` before recording baseline `HEAD` SHA and git tags.
- Add 9 deterministic assertion types to `evaluate_assertions()`: `not_contains`, `not_regex`, `file_not_exists`, `file_contains`, `file_regex`, `git_branch`, `git_no_new_commits`, `git_commit_matches`, `git_tags_unchanged`.
- Extend `Scenario` additively with optional `skill`, `tags`, and `setup_commands`; add `--skill` and `--tag` CLI filters and `Makefile` targets (`eval-smoke`, `eval-all`).
- Add offline fixture `test/evals/fixtures/dummy-app-openspec/` with `openspec.enabled: true`, `openspec/config.yaml`, `openspec/specs/todo-cli/spec.md`, zero-dependency invariant, and a `paired_files` rule (`src/cli.js` + `README.md`).
- Rework `config-gate-missing.json` (natural prompt, no "do not edit" hint) and remove the fake-prompt `ticket-kickoff-report-lint.json` smoke scenario.
- Update `test/evals/README.md` (linted with `output_lint.py --kind artifact --template`) and expand `test/python/test_evals.py` to unit-test every new feature with a stub agent.

### Out of Scope
- Adding the full 16 behavioral scenarios (handled in SK-58, SK-59, SK-60).
- Adding the generic `AI_PROVIDER_*` backend and GitHub Actions workflow (handled in SK-61).
- Adding third-party Python dependencies or LLM-as-a-judge.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layer `TEST`: updates `test/evals/run_evals.py`, `test/evals/README.md`, `test/evals/scenarios/`, `test/evals/fixtures/dummy-app-openspec/`, `test/python/test_evals.py`, and `Makefile`.
- All changes are backward-compatible with existing scenario JSON files.

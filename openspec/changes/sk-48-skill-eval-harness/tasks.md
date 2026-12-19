# Tasks

## 1. TEST — Ignore outputs and build eval runner

- [x] 1.1 Add `test/evals/output/` to `.gitignore` — verify with `git check-ignore -q test/evals/output/run.log`.
- [x] 1.2 Implement `test/evals/run_evals.py` (CLI presets `claude`/`codex`, custom `--cmd` template, isolated temp git repo, `finally` cleanup, timeout handling, missing CLI error, output writer under `test/evals/output/`, and deterministic assertions: `output_lint`, `git_clean`, `file_exists`, `contains`, `regex`) — verify with `python3 -m py_compile test/evals/run_evals.py` and `python3 -I test/evals/run_evals.py --help`.
- [x] 1.3 Add minimal project-agnostic fixtures under `test/evals/fixtures/` (`no-config/` and `basic-repo/`) and 2 smoke scenarios under `test/evals/scenarios/` (`config-gate-missing.json`, `ticket-kickoff-report-lint.json`) — verify with `python3 -I test/evals/run_evals.py --list`.
- [x] 1.4 Add `test/evals/README.md` documenting usage, presets, custom `--cmd`, scenario format, and output directory — verify with `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template test/evals/README.md`.
- [x] 1.5 Add `test/python/test_evals.py` covering stub command execution, passing and failing assertions (`output_lint`, `git_clean`, `file_exists`, `contains`, `regex`), missing CLI error, timeout handling, temp-dir cleanup, main repo isolation, and `git check-ignore` on `test/evals/output/` — verify with `python3 -m unittest test/python/test_evals.py`.

## 2. TEST — Full verification gate

- [ ] 2.1 Run the full verification gate: `python3 -I test/check_skills.py`, `python3 -m py_compile skills/*/scripts/*.py`, `npm test`, and `python3 -m unittest discover -s test/python` — verify all exit 0.
- [x] 2.2 Confirm `git diff --name-only origin/main` excludes `AGENTS.md`, `.agents/sdlc.yaml`, `.github/workflows/checks.yml`, `README.md`, `skills/`, and `package.json`.

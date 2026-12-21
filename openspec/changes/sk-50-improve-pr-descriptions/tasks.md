# Tasks

## 1. SKILL — PR body specification and worked example

- [x] 1.1 Update `skills/sdlc-config/references/integration.md` (`### PR body`) to the 6-section default layout (`Summary`, `Why`, `How`, `Design analysis`, `Non-functional impact`, `How to review & test`), Design Review and blast radius summary rules (including `<details>` wrapping and `N/A — <reason>`), footer restriction (`Ticket:` and `Closes #<n>` only), process-noise ban (`sdlc-*`, internal scripts, `OpenSpec`), and updated `{{repo.pr_template}}` requirement; verify with `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template skills/sdlc-config/references/integration.md`.
- [x] 1.2 Update `skills/sdlc-config/references/output-standard.md` (section 9) to list the 5 required `--kind pr` sections (`Summary`, `Why`, `How`, `Design analysis`, `Non-functional impact`) and the process-noise `WARN` rule; verify with `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template skills/sdlc-config/references/output-standard.md`.
- [x] 1.3 Rewrite `skills/sdlc-config/references/pr-body-example.md` with a realistic 6-section PR body (including a Mermaid code-path flow, an interface `diff` block, and a blast radius table) and zero workflow noise; verify with `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template skills/sdlc-config/references/pr-body-example.md` and `test_pr_body_worked_example_passes`.

## 2. SCRIPT — PR linter sections and process-noise check

- [x] 2.1 Update `skills/sdlc-config/scripts/output_lint.py` docstring and `PR_SECTIONS` to `("Summary", "Why", "How", "Design analysis", "Non-functional impact")` with no legacy alias for `What changes`; verify with `python3 -m py_compile skills/sdlc-config/scripts/output_lint.py`.
- [x] 2.2 Add `PR_NOISE_RE` and `check_pr_noise(body, allow, warn)` in `skills/sdlc-config/scripts/output_lint.py` and call it for `--kind pr` so prose outside code blocks mentioning `sdlc-*` or `OpenSpec` emits a non-blocking `WARN` unless allowed in `communication.allow`; verify with `python3 -m py_compile skills/sdlc-config/scripts/output_lint.py`.

## 3. TEST — Unit tests and full verification gate

- [x] 3.1 Update `test/python/test_output_lint.py` for the 5 required `--kind pr` sections (missing section, empty section, heading levels 2–4 and case, code-block headings, legacy `What changes` rejection) and add tests for `sdlc-*` / `OpenSpec` `WARN`, code-block and inline-backtick ignoring, `communication.allow`, and `pr-body-example.md` passing with zero `ERROR` and zero process-noise `WARN`; verify with `python3 -m unittest test/python/test_output_lint.py`.
- [x] 3.2 Run the full repository verification gate (`npm test`, `python3 -I test/check_skills.py`, `python3 -m py_compile skills/*/scripts/*.py`, `python3 -m unittest discover -s test/python`, and template lint across `README.md`, `skills/*/SKILL.md`, and `skills/sdlc-config/references/*.md`) and confirm all pass.

## 4. DOCS — Specification sync

- [x] 4.1 Confirm `openspec/changes/sk-50-improve-pr-descriptions/specs/pr-description/spec.md` matches the implemented PR body layout and linter behavior and passes `openspec validate "sk-50-improve-pr-descriptions" --strict --json`.

## Workflow follow-up

- Sync `openspec/specs/pr-description/spec.md` and archive `sk-50-improve-pr-descriptions` during PR review close-out (`sdlc-pr-review`).
- Land the PR with a breaking Conventional Commit title (`feat(SK-50)!: ...`) so Release Please documents the breaking PR template change.

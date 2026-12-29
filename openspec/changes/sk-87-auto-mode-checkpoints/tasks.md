# Tasks: [SK-87] Update auto-mode rules for PR and manual-test checkpoints

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| Ticket decision 1: auto mode skips only ready/draft and final manual-test yes/no questions; per-check answers remain | You | Tasks 1.2, 1.5, 3.4 |
| Ticket decision 2: update rules, skills, specs, and tests together; use recommendations and stop when unclear | You | Tasks 1.1–1.8, 3.1–3.4, 4.1–4.3 |
| Ticket decision 3: explicit `autonomy.gates` `ask` overrides remain binding | You | Tasks 1.2–1.3, 3.4 |
| Ticket decision 4: verification, failure, and critical stops remain active | You | Tasks 1.2–1.7, 3.4, 5.1 |
| Ticket decision 5: reuse lint/tests and add focused scenarios without inventing pass results | You | Tasks 3.1–3.4, 5.1 |
| Approved SK-82 reconciliation and project-rule edits | You | Tasks 1.1, 3.3, 4.2 |
| SK-86 dependency: preserve its report-template changes in wave 2 | You | Tasks 1.6–1.7, 4.3 |

## 1. SKILL — Project rules and shared checkpoint references

- [ ] 1.1 Update `AGENTS.md` and `.agents/sdlc.yaml` with only the approved routine auto-mode exception; keep `autonomy.auto_mode: false`, critical categories, Step 0, and review blockers unchanged, and verify with `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template AGENTS.md`, `python3 -I skills/sdlc-config/scripts/sdlc_config.py ready --skill sdlc-epic-delivery`, and `git diff --check`
- [ ] 1.2 Update `skills/sdlc-config/references/autonomy.md` gate rows, never-skip list, ask-override behavior, and automatic-choice recording; verify with `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template skills/sdlc-config/references/autonomy.md` and `python3 -I test/check_skills.py`
- [ ] 1.3 Update `skills/sdlc-config/references/integration-pr.md` and `integration-direct.md` so auto ready/draft uses existing recommendations, prior user answers and ask overrides remain binding, and no-clear-recommendation/host-refusal stops remain; verify with artifact lint on both files and `python3 -I test/check_skills.py`
- [ ] 1.4 Update `skills/sdlc-config/references/step0.md` and `sdlc.template.yaml` documentation for the approved exception without changing gate IDs or the default; verify with artifact lint on `step0.md` and `python3 -I skills/sdlc-config/scripts/sdlc_config.py ready --skill sdlc-ticket-kickoff`
- [ ] 1.5 Update `skills/sdlc-manual-test/SKILL.md` and `references/test-loop-and-report.md` to preserve every per-check developer answer and skip only the final ticket-comment/stack yes/no questions in auto mode; verify with artifact lint on both files and the no-fake-pass eval assertion
- [ ] 1.6 Update kickoff and epic ready/draft references in `skills/sdlc-ticket-kickoff/SKILL.md`, `references/implement-and-close.md`, `skills/sdlc-epic-delivery/SKILL.md`, and `references/waves-and-reports.md` after SK-86 lands; verify with artifact lint on each file and `python3 -I test/check_skills.py`
- [ ] 1.7 Update wild-frontend and PR-review close-out references without reverting SK-86 report templates; verify with artifact lint on `skills/wild-frontend-designer/references/promotion-and-closeout.md` and `skills/sdlc-pr-review/references/review-report.md`
- [ ] 1.8 If a skill summary changes, update `README.md` `## Skills` and `skills/sdlc-config/SKILL.md` `## Skill family` together; verify with `python3 -I test/check_skills.py` and `python3 -m unittest test.python.test_paired_files`

## 2. SCRIPT — Reuse configuration loading and validation

- [ ] 2.1 Keep `skills/sdlc-config/scripts/sdlc_config.py` reference loading and validation without adding a checkpoint engine; verify with `python3 -m py_compile skills/*/scripts/*.py` and `python3 -m unittest test.python.test_sdlc_config`

## 3. TEST — Focused unit, static, and eval coverage

- [ ] 3.1 Extend `test/python/test_sdlc_config.py` for the unchanged `auto_mode: false` default and explicit `gates.land: ask` reference loading; verify with `python3 -m unittest test.python.test_sdlc_config`
- [ ] 3.2 Extend `test/python/test_check_skills.py` or `test/check_skills.py` static checks to protect the autonomy gate table, critical categories, Part lines, and paired-file rule; verify with `python3 -I test/check_skills.py` and `python3 -m unittest test.python.test_check_skills`
- [ ] 3.3 Add the auto ready/draft eval scenario and update `test/evals/scenarios/epic-delivery-pr-upfront-ready-draft.json` for the approved SK-82 behavior while preserving its other assertions; verify with `python3 -m unittest test.python.test_evals` and `python3 -I test/evals/run_evals.py --scenario epic-delivery-pr-upfront-ready-draft`
- [ ] 3.4 Add focused eval scenarios for auto final manual-test choices with no fake pass, manual-mode questions, explicit ask overrides, and critical/failure stops; verify with `python3 -m unittest test.python.test_evals` and the focused scenario runs using the configured eval backend

## 4. DOCS — Specs, companion delta, and catalog

- [ ] 4.1 Add the `autonomy` delta and verify the complete change with `openspec validate sk-87-auto-mode-checkpoints --strict` and `python3 -I skills/sdlc-config/scripts/design_check.py design openspec/changes/sk-87-auto-mode-checkpoints/design.md`
- [ ] 4.2 Update `openspec/changes/sk-82-epic-delivery-at-once/specs/epic-delivery/spec.md` only for auto ready/draft resolution and update its ready/draft eval together; verify with `openspec validate sk-82-epic-delivery-at-once --strict` and `python3 -m unittest test.python.test_evals`
- [ ] 4.3 Update the README auto-mode explanation and paired catalog entries if summaries change; verify with the configured lint loop and `python3 -m unittest test.python.test_paired_files`

## 5. Verification — Full integration gate

- [ ] 5.1 Run the configured lint loop, `python3 -I test/check_skills.py`, `python3 -m py_compile skills/*/scripts/*.py`, `npm test`, and `python3 -m unittest discover -s test/python`; confirm every command passes and record the result

## Workflow follow-up

- Archive `sk-87-auto-mode-checkpoints` during PR close-out so `openspec/specs/autonomy/spec.md` becomes a living spec and specs are synced.
- Re-read SK-86 files before applying this change in wave 2; preserve SK-86 report-template changes and unrelated SK-82 behavior.

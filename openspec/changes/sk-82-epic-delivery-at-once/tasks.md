# Tasks: [SK-82] Deliver whole epic at once in sdlc-epic-delivery

## 1. SKILL — Config references and epic delivery skill

- [x] 1.1 Update `skills/sdlc-config/references/code-host.md` so `pr-create` accepts optional `<base>` (default `{{repo.default_branch}}`) for GitHub (`--base`) and GitLab (`--target-branch`), and verify with `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template skills/sdlc-config/references/code-host.md`
- [x] 1.2 Document optional `repo.epic_delivery` (`single_pr` | `stacked_prs`, default `single_pr`) in `skills/sdlc-config/references/sdlc.template.yaml` and `skills/sdlc-config/references/setup-and-doctor.md`, and verify with `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template skills/sdlc-config/references/setup-and-doctor.md`
- [x] 1.3 Update `skills/sdlc-epic-delivery/SKILL.md` (`<= 200` lines, preserving `Part:` line, all 4 gates, and `output_lint.py --kind pr` / `--landing`) for upfront Phase 2 resolution (including `ready vs draft`), build-all-before-publish, failure holdback, and Phase 0 resume across `single_pr` and `stacked_prs`, and verify with `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template skills/sdlc-epic-delivery/SKILL.md` and `python3 -I test/check_skills.py`
- [x] 1.4 Update `skills/sdlc-epic-delivery/references/waves-and-reports.md` for `single_pr` and `stacked_prs` (multi-parent linearization, parallel independent chains), identical ready/draft PR flow without auto-merge, OpenSpec archiving before PR publish, `review` stages, `direct` single push at the end, failure holdback and `--draft` refusal handling, and updated Phase 5 report, and verify with `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template skills/sdlc-epic-delivery/references/waves-and-reports.md`

## 2. SCRIPT — Config enum validation

- [x] 2.1 Add `"repo.epic_delivery": ("single_pr", "stacked_prs")` to `ENUMS` in `skills/sdlc-config/scripts/sdlc_config.py`, and verify with `python3 -m py_compile skills/sdlc-config/scripts/sdlc_config.py` and `python3 -I skills/sdlc-config/scripts/sdlc_config.py ready --skill sdlc-epic-delivery`

## 3. TEST — Unit tests and eval scenario

- [x] 3.1 Add unit tests for `repo.epic_delivery` (`single_pr`, `stacked_prs`, omitted default, and invalid value) in `test/python/test_sdlc_config.py`, and verify with `python3 -m unittest discover -s test/python`
- [x] 3.2 Update or add an eval scenario in `test/evals/scenarios/` covering upfront Phase 2 resolution / epic delivery topology proposal and `plan.approve` stop, and verify scenario schema validation with `python3 -m unittest test.python.test_evals`

## 4. DOCS — Paired skill catalog and full verification gate

- [x] 4.1 Check `README.md` (`## Skills`) and `skills/sdlc-config/SKILL.md` (`## Skill family`) paired files and update both in sync if the `sdlc-epic-delivery` summary changes, and verify with `python3 -I test/check_skills.py` and `python3 -m unittest test.python.test_paired_files`
- [x] 4.2 Run the full verification gate (`npm test`, `python3 -I test/check_skills.py`, `python3 -m unittest discover -s test/python`, `python3 -m py_compile skills/*/scripts/*.py`, and `output_lint.py --kind artifact --template` on all modified markdown files) and confirm every check passes

## Workflow follow-up

- Archive `sk-82-epic-delivery-at-once` during PR close-out so `openspec/specs/epic-delivery/spec.md` becomes a living spec.

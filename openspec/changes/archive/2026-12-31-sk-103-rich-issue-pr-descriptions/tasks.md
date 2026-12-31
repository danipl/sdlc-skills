# Tasks: SK-103 Rich Issue and PR Descriptions

## 1. SKILL

- [x] 1.1 Update `skills/sdlc-ticket-create/references/templates-and-reports.md` with `## Functional & Non-Functional Requirements`, `## Technical Context`, and expanded `## Decisions`. Verify with `output_lint.py --kind artifact --template`.
- [x] 1.2 Update `skills/sdlc-ticket-create/SKILL.md` to run `output_lint.py --kind ticket` and verify the new required sections in the quality gate (keep `SKILL.md` <= 200 lines).
- [x] 1.3 Update `skills/sdlc-config/references/integration-pr.md`, `skills/sdlc-config/references/pr-body-example.md`, and `skills/sdlc-epic-delivery/references/waves-and-reports.md` to source diagrams, interface diffs, invariants, decisions, and blast radius from `design.md` and the ticket in `## Design analysis` (for both single-ticket and epic `single_pr`).

## 2. SCRIPT

- [x] 2.1 Generalize `check_pr_sections` into `check_required_sections` in `skills/sdlc-config/scripts/output_lint.py`, add `--kind ticket`, add `How to review & test` to `PR_SECTIONS`, and add `check_pr_design_analysis`. Verify with `python3 -m py_compile skills/sdlc-config/scripts/output_lint.py`.

## 3. TEST

- [x] 3.1 Add unit tests in `test/python/test_output_lint.py` covering `--kind ticket` (pass, missing section, empty section, trivial `N/A —` Technical Context) and tightened `--kind pr` (missing `How to review & test`, thin non-`N/A` `Design analysis`, structured evidence pass, `N/A —` pass, `pr-body-example.md` pass).

## 4. Verification

- [x] 4.1 Run `npm test`, `python3 test/check_skills.py`, `python3 -m unittest discover -s test/python`, and `output_lint.py --kind artifact --template` on all edited skills and references.

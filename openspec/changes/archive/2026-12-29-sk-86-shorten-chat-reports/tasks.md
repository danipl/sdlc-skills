# Tasks

## 1. SKILL

- [x] 1.1 Update `output-standard.md` and the chat Design Review rules to omit unused optional analysis sections while keeping required content; verify artifact lint passes on both files.
- [x] 1.2 Update kickoff and audit chat report templates; add the Required/Optional Design Review facts marker to kickoff reports; verify required `Decisions` and last-line sections remain and no fixed `N/A` rule remains.
- [x] 1.3 Update only the ticket-create chat report portion; verify the ticket body format is unchanged and artifact lint passes.
- [x] 1.4 Update epic-delivery, manual-test, pr-feedback, and pr-review chat report templates; verify focused report lint fixtures pass.
- [x] 1.5 Update release, grill, config, and wild-frontend-designer chat report templates; verify each keeps its output-standard reference and `Decisions` section.
- [x] 1.6 Confirm `triage_gate.py`, the Context Brief template, PR body templates, and active SK-50/SK-31 changes are unchanged; verify the diff contains only allowed paths.

## 2. SCRIPT

- [x] 2.1 Extend `design_check.py` report handling to accept an omitted Design Review section only with an Optional facts marker; keep Required or unknown marker errors and present-section gate checks; verify focused `test_design_check.py` cases pass.
- [x] 2.2 Keep `output_lint.py` required report checks unchanged; verify missing `TL;DR`, `Decisions`, and invalid last lines still fail in `test_output_lint.py`.

## 3. TEST

- [x] 3.1 Add focused `test_output_lint.py` cases for omitted optional sections and missing required content; verify `python3 -m unittest discover -s test/python -p "test_output_lint.py"` passes.
- [x] 3.2 Add focused `test_design_check.py` cases for Optional omission, Required or unknown marker failures, and retained gate failures; verify `python3 -m unittest discover -s test/python -p "test_design_check.py"` passes.
- [x] 3.3 Run static skill guards and the full unit suite; verify `python3 -I test/check_skills.py` and `python3 -m unittest discover -s test/python` pass.

## 4. DOCS

- [x] 4.1 Update the README Output standard summary without changing `README.md ## Skills`; verify artifact lint and the paired catalog check pass.
- [x] 4.2 Confirm `report-format` is the only spec delta and PR/ticket specs plus active SK-50/SK-31 changes are untouched; verify `openspec validate sk-86-shorten-chat-reports --strict` passes.

## 5. Verification

- [x] 5.1 Run the configured lint loop, `python3 -I test/check_skills.py`, `python3 -m py_compile skills/*/scripts/*.py`, `npm test`, and `python3 -m unittest discover -s test/python`; verify every command passes.

## Workflow follow-up

- Archive the change after review and landing requirements are satisfied; verify the living `report-format` spec contains the delta.
- Confirm active SK-50 and SK-31 changes remain untouched.

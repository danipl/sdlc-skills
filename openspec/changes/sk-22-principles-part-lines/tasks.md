# Tasks

## 1. SKILL

- [ ] 1.1 Write `skills/sdlc-config/references/principles.md` with a link to `docs/VISION.md`, and load it in `step0.md` section 0.2. Verify: `output_lint.py --kind artifact --template` on both files prints `RESULT PASS`.
- [ ] 1.2 Add the `## Decisions` section to the skeleton in `output-standard.md` section 2 and to the checklist in section 9. Verify: `output_lint.py --kind artifact --template` prints `RESULT PASS`.
- [ ] 1.3 Add `## Decisions` to every report template that a skill lints with `--kind report`. Verify: for each SKILL.md that names `--kind report`, its report template contains `## Decisions`.
- [ ] 1.4 Add the Part line under the title of all 13 SKILL.md files (SK-21 Decision D1). Verify: `grep -c '^Part: ' skills/*/SKILL.md` shows 1 for each file.
- [ ] 1.5 Move kickoff "Diagram rules (section 1)" to `skills/sdlc-ticket-kickoff/references/report-diagrams.md` and link it. Verify: `wc -l skills/sdlc-ticket-kickoff/SKILL.md` is under 500.

## 2. SCRIPT

- [ ] 2.1 Add `check_decisions` to `output_lint.py` and call it for `--kind report`. Verify: a report without the section prints `missing '## Decisions' section` and `RESULT FAIL`.

## 3. TEST

- [ ] 3.1 Add tests to `test/python/test_output_lint.py`: missing section, empty section, `N/A` line passes, `--kind artifact` unchanged; add the section to the `REPORT` sample. Verify: `python3 -m unittest discover -s test/python` passes.

## 4. DOCS

- [ ] 4.1 Link `principles.md` from README "Output standard". Verify: `python3 -I test/check_skills.py` prints `RESULT PASS`.

## 5. Verification gate

- [ ] 5.1 Lint a sample kickoff report that ends with a Decisions table. Verify: `output_lint.py --kind report` prints `RESULT PASS`.
- [ ] 5.2 Run the verification gate (`lint`, `typecheck`, `test` from `.agents/sdlc.yaml`). Verify: every command passes.

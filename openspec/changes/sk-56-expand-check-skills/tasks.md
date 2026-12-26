# Tasks

## 1. TEST — Expand `test/check_skills.py`

- [ ] 1.1 Add `check_step0(names)` to `test/check_skills.py` verifying every skill except `sdlc-config` links `step0.md` and names `sdlc_config.py ready --skill <name>`.
- [ ] 1.2 Add `check_output_standard_and_decisions(names)` verifying every skill references `output-standard.md` and every skill with a `> **TL;DR**` report template includes `## Decisions`.
- [ ] 1.3 Add `check_gate_ids(names)` parsing section 2 of `skills/sdlc-config/references/autonomy.md` and validating every gate ID listed after `Guards:` in each skill's `Part:` line.
- [ ] 1.4 Add `check_living_spec_guards()` verifying `output_lint.py --kind pr` in `sdlc-ticket-kickoff` and `sdlc-epic-delivery`, and `ticket-decisions.md` in `sdlc-ticket-audit`.
- [ ] 1.5 Add `check_eval_scenarios(names)` validating every `test/evals/scenarios/*.json` (valid JSON object, existing fixture under `test/evals/fixtures/`, non-empty `assertions` list, valid `skill` name when set) and wire all 5 checks into `main()`.

## 2. TEST — Unit tests and verification

- [ ] 2.1 Update `test/python/test_check_skills.py` `setUp()` to copy `test/evals/fixtures` and `test/evals/scenarios`, and add pass/fail unit tests for all 5 new check groups.
- [ ] 2.2 Run the verification gate (`python3 -I test/check_skills.py`, `python3 -m unittest discover -s test/python`, `npm test`, and `output_lint.py`).

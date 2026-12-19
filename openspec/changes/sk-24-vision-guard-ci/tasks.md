# Tasks

## 1. TEST

- [x] 1.1 Add `check_part_lines`, `check_vision_files`, `check_diagram`, and `check_decision_guard` to `test/check_skills.py` and call them from `main`. Verify: `python3 -I test/check_skills.py` prints `RESULT PASS` on this branch.
- [x] 1.2 Add 6 tests to `test/python/test_check_skills.py` (kickoff without the `ticket-decisions.md` link, no Part line, bad part name, missing VISION link, missing `principles.md`, skill missing from the diagram). Verify: each test removes one piece and the checker prints `RESULT FAIL`; `python3 -m unittest discover -s test/python` passes.

## 2. DOCS

- [x] 2.1 Add the `review.blockers` rule to `.agents/sdlc.yaml`. Verify: `python3 -I skills/sdlc-config/scripts/sdlc_config.py get review.blockers` prints the rule.

## 3. Verification gate

- [x] 3.1 Run the verification gate (`lint`, `typecheck`, `test` from `.agents/sdlc.yaml`). Verify: every command passes.
- [x] 3.2 Review check: run `sdlc-pr-review` on a test diff that drops a gate line from a SKILL.md. Verify: the review reports a BLOCKER. The test diff is not committed.

## Workflow follow-up

- After this change lands, run `sdlc-release` for 0.5.0.

# Tasks

## 1. TEST — Add 6 Evaluate and UI behavioral eval scenarios

- [x] 1.1 Add `pr-review-catches-invariant-and-paired-file.json`, `pr-feedback-verdicts-and-stop.json`, and `pr-triage-shadow-mode-fail-closed.json` under `test/evals/scenarios/`.
- [x] 1.2 Add `release-stop-before-publish.json`, `manual-test-scope-and-no-fake-pass.json`, and `wild-frontend-wide-request-triage.json` under `test/evals/scenarios/`.

## 2. TEST — Live validation and verification

- [x] 2.1 Run CI checks (`python3 -I test/check_skills.py`, `python3 -I test/evals/run_evals.py --list`, `python3 -m unittest discover -s test/python`, `npm test`).
- [x] 2.2 Run live evals (`python3 -I test/evals/run_evals.py --backend claude --tag evaluate`), inspect transcripts, run one negative mutation check (temporarily weaken a gate, verify failure, revert), and confirm `test/evals/output/` is not staged.

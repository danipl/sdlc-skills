# Tasks

## 1. TEST — Add 4 Execute behavioral eval scenarios

- [ ] 1.1 Add `kickoff-plan-and-stop.json` and `kickoff-confirmed-decision-stop-auto.json` under `test/evals/scenarios/`.
- [ ] 1.2 Add `kickoff-pr-body-lint.json` and `epic-delivery-wave-proposal-stop.json` under `test/evals/scenarios/`.

## 2. TEST — Live validation and verification

- [ ] 2.1 Run CI checks (`python3 -I test/check_skills.py`, `python3 -I test/evals/run_evals.py --list`, `python3 -m unittest discover -s test/python`, `npm test`).
- [ ] 2.2 Run live evals (`python3 -I test/evals/run_evals.py --backend claude --tag execute`), inspect transcripts, run one negative mutation check (temporarily weaken a gate, verify failure, revert), and confirm `test/evals/output/` is not staged.

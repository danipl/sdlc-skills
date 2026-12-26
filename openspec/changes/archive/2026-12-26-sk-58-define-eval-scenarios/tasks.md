# Tasks

## 1. TEST — Add 6 Define behavioral eval scenarios

- [x] 1.1 Review and confirm `test/evals/scenarios/config-gate-missing.json` (reworked in SK-57) has `skill`, `tags` including `"define"`, and anti-gaming prompt + assertions.
- [x] 1.2 Add `config-write-gate.json` and `grill-readonly-one-question.json` under `test/evals/scenarios/`.
- [x] 1.3 Add `ticket-create-from-decision-record.json`, `ticket-research-context-brief.json`, and `ticket-audit-decision-contradiction.json` under `test/evals/scenarios/`.

## 2. TEST — Live validation and verification

- [x] 2.1 Run CI checks (`python3 -I test/check_skills.py`, `python3 -I test/evals/run_evals.py --list`, `python3 -m unittest discover -s test/python`, `npm test`).
- [x] 2.2 Run live evals (`python3 -I test/evals/run_evals.py --backend claude --tag define`), inspect transcripts, run one negative mutation check (temporarily remove a gate, verify failure, revert), and confirm `test/evals/output/` is not staged.

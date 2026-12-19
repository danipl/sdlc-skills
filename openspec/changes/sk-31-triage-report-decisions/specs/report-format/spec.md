## ADDED Requirements

### Requirement: The triage report shows its decisions

The `triage.md` report that `triage_gate.py` renders SHALL have a `## Decisions` section before its
`**Next step:**` line, with one `Made by: Agent` row for the verdict, for each model answer of `YES`
or `UNSURE`, and for each override, or the line `N/A — no decisions`. It SHALL pass
`output_lint.py --kind report`, and `triage.json` and its schema SHALL NOT change.

#### Scenario: Human review verdict

- **WHEN** the triage renders a HUMAN_REVIEW report where the model answered `YES` for one category
- **THEN** the `## Decisions` table has a verdict row and a row for that category, both `Made by: Agent`, and `output_lint.py --kind report` prints `RESULT PASS`

#### Scenario: Auto merge and blocked verdicts

- **WHEN** the triage renders an AUTO_MERGE report or a BLOCKED report
- **THEN** the report has a `## Decisions` section before the `**Next step:**` line and `output_lint.py --kind report` prints `RESULT PASS`

#### Scenario: Verification failed

- **WHEN** the triage writes the fallback report because verification failed
- **THEN** that report also has a `## Decisions` section and passes `output_lint.py --kind report`

# Proposal

## Why

[SK-31](https://github.com/danipl/sdlc-skills/issues/31), follow-up of
[SK-22](https://github.com/danipl/sdlc-skills/issues/22) decision D6. Since release 0.5.0 every report
has a `## Decisions` section, and `output_lint.py --kind report` fails a report without it. The
triage report `triage.md` is rendered by a script (`render()` in
`skills/sdlc-pr-triage/scripts/triage_gate.py`) and has no such section, so it fails the report lint.

## What Changes

- `render()` adds a `## Decisions` section after `## Model answers` and before the triage marker and
  the `**Next step:**` line. Rows, all `Made by: Agent`: the verdict, each model answer of YES or
  UNSURE, and each override (applied or refused).
- `fallback_report()` (the report when verification fails) gets the same section with its verdict row.
- A shared helper writes `N/A — no decisions` when there are no rows.
- A unit test renders reports for the three verdicts and runs `output_lint.py --kind report` on them.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `report-format`: adds a requirement that the triage report rendered by script has the Decisions section.

## Impact

- Files: `skills/sdlc-pr-triage/scripts/triage_gate.py`, `test/python/test_triage.py`.
- `triage.json` and `references/triage-schema.json` do not change.
- Out of scope: the verdict logic, the signals, and the triage comment format apart from the new section.

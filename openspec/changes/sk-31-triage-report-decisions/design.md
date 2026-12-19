# Design

## Context

See `proposal.md` for the reason. Facts today:

- `render()` in `skills/sdlc-pr-triage/scripts/triage_gate.py:647` writes the title, TL;DR, facts
  table, "What to fix first", "What a human must check", "Model answers", the
  `<!-- sdlc:triage:v1 … -->` marker, and `**Next step:**`.
- `fallback_report()` at `triage_gate.py:508` writes the report when verification fails.
- `check_decisions` in `skills/sdlc-config/scripts/output_lint.py:104` reads the lines after
  `## Decisions` until the next heading or the `**Next step:**` line.

## Goals / Non-Goals

**Goals:**
- The triage report passes `output_lint.py --kind report` for every verdict.
- A reader sees in one table which decisions the triage made.

**Non-Goals:**
- No change to `triage.json`, `triage-schema.json`, the verdict logic, or the signals.

## Layers

| Layer | Change |
| :--- | :--- |
| SKILL | None |
| SCRIPT | `triage_gate.py`: new helper `decisions_section(rows)`; `render()` and `fallback_report()` call it |
| CLI | None |
| TEST | `test/python/test_triage.py`: lint the rendered report for each verdict and the fallback report |
| INFRA | None |
| DOCS | None |

Paired files: none touched.

Invariants:
- Project-agnostic: the rows come from `triage.json` values, not from project text in the skill.
- Approval gates: no gate changes; the triage verdict logic is untouched.
- Step 0: not touched.

## File changes

| File | Change |
| :--- | :--- |
| `skills/sdlc-pr-triage/scripts/triage_gate.py` | New `decisions_section(rows)`; `render()` adds rows for verdict, YES/UNSURE answers, overrides; `fallback_report()` adds the verdict row |
| `test/python/test_triage.py` | New test class that lints rendered reports with `output_lint.py --kind report` |

## Design Review

N/A — one script function gains a report section; no interface, contract, or state machine changes.

## Decisions

- **D1. Every row is `Made by: Agent`.** The triage runs without the user. The verdict, the model
  answers, and the choice to apply or refuse an override are all made by the gate or the model.
- **D2. Rows come from fields already in `triage.json`.** `verdict`, `judgment`, and `overrides`
  hold everything the table needs, so the schema does not change.
- **D3. Refused overrides are rows too.** Refusing an override is a decision of the gate; the row says
  `refused` and the reason.
- **D4. Position.** The section comes after `## Model answers` and before the marker comment, so the
  marker and `**Next step:**` stay the last lines, as the comment readers expect.
- **D5. `N/A — no decisions` stays in the helper.** `render()` always has a verdict row, so it never
  writes it; the helper still writes it for an empty list, as the output standard says.
- **D6. Table cells are escaped.** A `|` in an override value or reason becomes `\|`, so the table
  stays valid.

## Risks / Trade-offs

- [Longer PR comment] The triage comment gains a few lines. → The table has one row per decision and
  no evidence text.

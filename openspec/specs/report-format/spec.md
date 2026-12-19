# report-format Specification

## Purpose

The fixed shape of every report an sdlc skill writes, so the user always sees which decisions were theirs, which were the agent's, and which are open; and the Part line that names which part of the vision each skill serves.

## Requirements

### Requirement: Every report shows its decisions

Every report that a skill writes SHALL have a `## Decisions` section before its last line. The
section SHALL hold either a table with the columns `Decision`, `Made by`, and `Where`, or the single
line `N/A — no decisions`. `Made by` SHALL be one of `You`, `Agent`, `Agent (auto)`, or `Deferred`.

#### Scenario: Report with decisions

- **WHEN** a skill run ends after the user chose an option and the agent picked a helper name
- **THEN** the final report has a `## Decisions` table with one row `Made by: You` and one row `Made by: Agent`

#### Scenario: Report with no decisions

- **WHEN** a skill run made no decision
- **THEN** the final report has a `## Decisions` section with the line `N/A — no decisions`

### Requirement: The linter rejects a report without decisions

`output_lint.py --kind report` SHALL print an `ERROR` and `RESULT FAIL` when the report has no
`## Decisions` heading, or when the section has neither a table with a `Made by` column nor a line
that starts with `N/A —`. It SHALL NOT apply this check to `--kind artifact`, `commit`, or `step`.

#### Scenario: Missing section

- **WHEN** `output_lint.py --kind report` reads a report with no `## Decisions` heading
- **THEN** it prints `missing '## Decisions' section` and `RESULT FAIL`, and exits with code 1

#### Scenario: Empty section

- **WHEN** the `## Decisions` heading is followed by the next heading with nothing between
- **THEN** it prints an `ERROR` that the section needs a table or `N/A — <reason>`, and exits with code 1

#### Scenario: Other kinds unchanged

- **WHEN** `output_lint.py --kind artifact` reads a text with no `## Decisions` heading
- **THEN** it does not report a missing Decisions section

### Requirement: Every skill names its part of the vision

Every `skills/*/SKILL.md` SHALL have one line `Part: <parts> · Guards: <gate ids>` right after its
title, where `<parts>` is one or two of `Define`, `Execute`, `Evaluate`, and the gate ids come from
`skills/sdlc-config/references/autonomy.md`. The line MAY end with a link to `principles.md`.

#### Scenario: Skill that spans two parts

- **WHEN** a reader opens `skills/sdlc-ticket-kickoff/SKILL.md`
- **THEN** the line under the title reads `Part: Define, Execute · Guards: …`

# ticket-decisions Specification

## Purpose

How a decision the user confirmed in Define stays marked in the ticket, and how kickoff and audit keep the plan from changing it without asking.

## Requirements

### Requirement: Tickets keep confirmed decisions in a table

A ticket created by `sdlc-ticket-create` from an `sdlc-grill` Decision Record SHALL have a
`## Decisions` section with a table of the columns `#`, `Topic`, and `Decision`. Its rows SHALL be the
Decision Record's Confirmed Decisions and Accepted Defaults. A ticket created without a Decision
Record SHALL NOT have the section.

#### Scenario: Ticket from a Decision Record

- **WHEN** `sdlc-ticket-create` writes a ticket from a Decision Record with 2 confirmed decisions and 1 accepted default
- **THEN** the ticket body has a `## Decisions` table with 3 rows

#### Scenario: Ticket without a Decision Record

- **WHEN** `sdlc-ticket-create` writes a ticket with no Decision Record
- **THEN** the ticket body has no `## Decisions` section

### Requirement: Kickoff enforces each decision row

`sdlc-ticket-kickoff` SHALL treat every row of the ticket's `## Decisions` table as a confirmed
decision (critical category `confirmed_decision`). When the plan would contradict a row, kickoff SHALL
stop and ask the user with a Decision Brief, also in auto mode. `design.md` SHALL cite the rows it
implements by number.

#### Scenario: Plan contradicts a row

- **WHEN** row 2 says "only the host can change settings" and the plan lets every player change them
- **THEN** kickoff stops before the approval report with a critical decision brief that names row 2, also in auto mode

#### Scenario: Plan follows the rows

- **WHEN** the plan implements rows 1 and 3
- **THEN** `design.md` Decisions names "ticket decision 1" and "ticket decision 3"

#### Scenario: Old ticket without a table

- **WHEN** the ticket has no `## Decisions` section
- **THEN** kickoff runs as before and writes "no confirmed decisions listed" in its analysis

### Requirement: Audit reports a contradiction

`sdlc-ticket-audit` SHALL report a problem when the ticket's Scope or Definition of Done contradicts a
row of its own `## Decisions` table.

#### Scenario: Scope contradicts a row

- **WHEN** row 1 says "no new critical category" and Scope adds one
- **THEN** the audit report lists a problem that names row 1 and the Scope line

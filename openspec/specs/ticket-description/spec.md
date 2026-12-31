# ticket-description Specification

## Purpose

TBD - created by archiving change sk-103-rich-issue-pr-descriptions. Update Purpose after archive.

## Requirements

### Requirement: Ticket body template includes requirements, technical context, and decisions

`sdlc-ticket-create` SHALL template every created issue body with `## Problem`, `## Goal`,
`## Scope`, `## Out of Scope`, `## Functional & Non-Functional Requirements`, `## Technical Context`
(invariants touched, paired files, new or modified interfaces, and a Mermaid diagram for non-trivial
changes; trivial changes MAY state `N/A — <reason>`), `## Dependencies`, optional `## Decisions`
(from `sdlc-grill`, research, or discussion), optional `## Open Questions`, and `## Definition of Done`.

#### Scenario: Non-trivial ticket creation

- **WHEN** `sdlc-ticket-create` creates a feature or multi-layer ticket
- **THEN** `$SCRATCH/body.md` includes non-empty `Functional & Non-Functional Requirements` and `Technical Context` with invariants, interfaces, and a Mermaid diagram

#### Scenario: Trivial ticket creation

- **WHEN** `sdlc-ticket-create` creates a small copy or single-file ticket
- **THEN** `## Technical Context` states `N/A — <reason>` and passes the linter

### Requirement: The linter checks a ticket body

`output_lint.py --kind ticket` SHALL print an `ERROR` and `RESULT FAIL` when any of `Problem`,
`Goal`, `Scope`, `Out of Scope`, `Functional & Non-Functional Requirements`, `Technical Context`, or
`Definition of Done` is missing (heading level 2 to 4, case ignored) or empty, and SHALL apply all
writing checks of `--kind artifact`.

#### Scenario: Complete ticket body passes

- **WHEN** `output_lint.py --kind ticket` reads a body containing all 7 required non-empty sections and clean prose
- **THEN** it prints `RESULT PASS` and exits with code 0

#### Scenario: Missing required ticket section fails

- **WHEN** `output_lint.py --kind ticket` reads a body missing `## Technical Context`
- **THEN** it prints `missing 'Technical Context' section` and `RESULT FAIL`, and exits with code 1

### Requirement: Ticket creation quality gate runs the ticket linter

`sdlc-ticket-create` SHALL run `output_lint.py --kind ticket` on `$SCRATCH/body.md` before calling
tracker `create` and SHALL verify all required sections during read-back.

#### Scenario: Ticket body fails lint before creation

- **WHEN** `output_lint.py --kind ticket` reports an `ERROR` on `$SCRATCH/body.md`
- **THEN** `sdlc-ticket-create` fixes the body and re-runs the linter until `RESULT PASS` before creating the issue

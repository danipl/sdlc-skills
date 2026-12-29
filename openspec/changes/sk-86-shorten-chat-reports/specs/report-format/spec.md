# Spec Delta

## ADDED Requirements

### Requirement: Chat reports omit unused optional analysis sections

When an optional analysis section does not apply, a chat report SHALL omit its heading and body
instead of writing `N/A`. This rule applies only to chat reports, not to ticket bodies, PR bodies,
triage reports posted to PRs, or Context Brief artifact files.

#### Scenario: Optional section does not apply

- **WHEN** a chat report has an optional analysis section that does not apply
- **THEN** the report omits that section's heading and body and does not print an `N/A` placeholder for it

#### Scenario: Ticket or PR body is unchanged

- **WHEN** a ticket body or PR body has an unused optional analysis section
- **THEN** its existing required sections and format remain unchanged

### Requirement: Chat reports keep required content

When optional analysis sections are omitted, a chat report SHALL retain its `TL;DR`, required facts,
`## Decisions` section, and final `**Next step:**` or `**Recommendation:**` line.

#### Scenario: Required content remains after omission

- **WHEN** a chat report omits optional analysis sections
- **THEN** the report retains `TL;DR`, required facts, `## Decisions`, and `Next step` or `Recommendation`

### Requirement: Report validation accepts omitted optional sections

Report validation SHALL accept a chat report with an omitted optional analysis section when required
sections and gate checks pass. It SHALL continue to reject a report that lacks `TL;DR`, `## Decisions`,
or required gate evidence. A kickoff report SHALL mark `Design Review` as `Required` or `Optional` in
its facts table. An omitted `Design Review` section SHALL pass only when the marker is `Optional`; a
missing or unknown marker SHALL be treated as `Required`.

#### Scenario: Optional Design Review is omitted

- **WHEN** a kickoff chat report marks `Design Review` as `Optional`, omits the section, and all required checks pass
- **THEN** report validation prints `RESULT PASS`

#### Scenario: Required Design Review is omitted

- **WHEN** a kickoff chat report marks `Design Review` as `Required` or has no marker and omits the section
- **THEN** report validation prints an `ERROR` and `RESULT FAIL`

#### Scenario: Required content is missing

- **WHEN** a chat report lacks `## Decisions` or required gate evidence despite omitting optional sections
- **THEN** report validation prints an `ERROR` and `RESULT FAIL`

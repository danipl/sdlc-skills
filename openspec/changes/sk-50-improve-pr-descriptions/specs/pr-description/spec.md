# Spec Delta

## MODIFIED Requirements

### Requirement: Default PR body for human reviewers

When `{{repo.pr_template}}` does not exist, a skill that creates a PR SHALL write the body with 6
sections in order: `## Summary`, `## Why`, `## How`, `## Design analysis`, `## Non-functional impact`,
and `## How to review & test`. The footer SHALL keep only `Ticket: [<ID>](<ID-URL>)` and
`Closes #<n>` (when configured). The body SHALL exclude `sdlc-*` skill names, internal script names,
`OpenSpec` links or mentions, gate result tables, and workflow narration.

#### Scenario: Repository without a PR template

- **WHEN** kickoff creates a PR in a repository with no `{{repo.pr_template}}`
- **THEN** the PR body has the 6 sections in order, `Design analysis` summarizes Design Review and blast radius (or writes `N/A — <reason>` for trivial changes), `Non-functional impact` says `None` when there is none, and the footer keeps only `Ticket:` and `Closes #<n>`

#### Scenario: Repository with a PR template

- **WHEN** kickoff creates a PR in a repository with a `{{repo.pr_template}}`
- **THEN** the body fills the template and includes non-empty `Summary`, `Why`, `How`, `Design analysis`, and `Non-functional impact` headings (level 2 to 4)

#### Scenario: Large Design analysis content

- **WHEN** `design.md` has more than 3 interface code blocks or a large blast radius table
- **THEN** `## Design analysis` wraps the extra blocks or large table in a `<details>` element

### Requirement: The linter checks a PR body

`output_lint.py --kind pr` SHALL print an `ERROR` and `RESULT FAIL` when any of `Summary`, `Why`,
`How`, `Design analysis`, or `Non-functional impact` is missing (heading level 2 to 4, case ignored)
or has no text before the next heading, with no legacy alias for `What changes`. It SHALL emit a
non-blocking `WARN` when prose outside code blocks mentions `sdlc-*` skill names or `OpenSpec`,
respecting `communication.allow`, and SHALL apply `--kind artifact` checks.

#### Scenario: Missing section

- **WHEN** `output_lint.py --kind pr` reads a body with no `## Design analysis` heading
- **THEN** it prints `missing 'Design analysis' section` and `RESULT FAIL`, and exits with code 1

#### Scenario: Legacy heading is rejected

- **WHEN** `output_lint.py --kind pr` reads a body with `## What changes` instead of `## Summary`, `## How`, and `## Design analysis`
- **THEN** it prints `ERROR` lines for the missing sections and `RESULT FAIL`, and exits with code 1

#### Scenario: Empty section

- **WHEN** the `## Summary` heading is followed by the next heading with nothing between
- **THEN** it prints an `ERROR` that the `Summary` section is empty, and exits with code 1

#### Scenario: Process-noise warning in prose

- **WHEN** `output_lint.py --kind pr` reads prose outside code blocks that mentions `sdlc-ticket-kickoff` or `OpenSpec`
- **THEN** it prints a `WARN` line for each mention and still prints `RESULT PASS` with exit code 0 when no `ERROR` exists

#### Scenario: Process-noise ignored in code blocks and allowed terms

- **WHEN** `sdlc-ticket-kickoff` or `OpenSpec` appears inside a fenced code block, inside inline backticks, or in `communication.allow` in `.agents/sdlc.yaml`
- **THEN** `output_lint.py --kind pr` prints no process-noise `WARN` for that mention

#### Scenario: Worked example passes

- **WHEN** `output_lint.py --kind pr` reads the body in `skills/sdlc-config/references/pr-body-example.md`
- **THEN** it prints `RESULT PASS` with no `ERROR` and no process-noise `WARN`

### Requirement: Skills lint the PR body before creating the PR

`sdlc-ticket-kickoff` and `sdlc-epic-delivery` SHALL run `output_lint.py --kind pr` on
`$SCRATCH/pr-body.md` before code host `pr-create`, and SHALL fix every `ERROR` first.

#### Scenario: Body fails the lint

- **WHEN** the body has no `Design analysis` section
- **THEN** the skill adds it and lints again before it creates the PR

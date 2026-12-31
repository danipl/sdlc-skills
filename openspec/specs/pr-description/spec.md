# pr-description Specification

## Purpose

TBD - created by archiving change sk-36-pr-body-for-reviewers. Update Purpose after archive.

## Requirements

### Requirement: Default PR body for human reviewers

When `{{repo.pr_template}}` does not exist, a PR body SHALL have 6 sections in order: `## Summary`,
`## Why`, `## How`, `## Design analysis`, `## Non-functional impact`, and `## How to review & test`.
`## Design analysis` SHALL pull diagrams, interface diffs, invariants, decisions, and blast radius
from `design.md` and the ticket (or state `N/A — <reason>` for trivial changes), for both
single-ticket and epic `single_pr` PRs. The footer SHALL keep only `Ticket:` and `Closes #<n>`.

#### Scenario: Repository without a PR template

- **WHEN** kickoff or epic delivery creates a PR in a repository with no `{{repo.pr_template}}`
- **THEN** the PR body has the 6 sections in order, `Design analysis` pulls diagrams, interface diffs, invariants, decisions, and blast radius from `design.md` and the ticket (or writes `N/A — <reason>` for trivial changes), `Non-functional impact` says `None` when there is none, and the footer keeps only `Ticket:` and `Closes #<n>`

#### Scenario: Repository with a PR template

- **WHEN** kickoff creates a PR in a repository with a `{{repo.pr_template}}`
- **THEN** the body fills the template and includes non-empty `Summary`, `Why`, `How`, `Design analysis`, `Non-functional impact`, and `How to review & test` headings (level 2 to 4)

### Requirement: The linter checks a PR body

`output_lint.py --kind pr` SHALL fail when any of `Summary`, `Why`, `How`, `Design analysis`,
`Non-functional impact`, or `How to review & test` is missing (level 2 to 4, case ignored) or empty.
Non-`N/A —` `Design analysis` SHALL include structured design evidence (fenced block, table, or
invariants/decisions bullets). It SHALL warn on `sdlc-*` or `OpenSpec` in prose outside code blocks
(respecting `communication.allow`) and run `--kind artifact` checks.

#### Scenario: Missing section

- **WHEN** `output_lint.py --kind pr` reads a body with no `## Non-functional impact` heading
- **THEN** it prints `missing 'Non-functional impact' section` and `RESULT FAIL`, and exits with code 1

#### Scenario: Empty section

- **WHEN** the `## Why` heading is followed by the next heading with nothing between
- **THEN** it prints an `ERROR` that the `Why` section is empty, and exits with code 1

#### Scenario: Missing How to review & test section

- **WHEN** `output_lint.py --kind pr` reads a body with no `## How to review & test` heading
- **THEN** it prints `missing 'How to review & test' section` and `RESULT FAIL`, and exits with code 1

#### Scenario: Non-N/A Design analysis without structured evidence

- **WHEN** `output_lint.py --kind pr` reads a body whose `## Design analysis` contains only a plain one-line sentence and does not start with `N/A —`
- **THEN** it prints an `ERROR` requiring structured design evidence (diagram, diff/code block, table, or explicit invariants/decisions) and exits with code 1

#### Scenario: Trivial Design analysis with N/A reason passes

- **WHEN** `output_lint.py --kind pr` reads a body whose `## Design analysis` starts with `N/A — small documentation change.`
- **THEN** it passes the `Design analysis` check

#### Scenario: Worked example passes

- **WHEN** `output_lint.py --kind pr` reads the body in `skills/sdlc-config/references/pr-body-example.md`
- **THEN** it prints `RESULT PASS` with no `ERROR` and no process-noise `WARN`

### Requirement: Skills lint the PR body before creating the PR

`sdlc-ticket-kickoff` and `sdlc-epic-delivery` SHALL run `output_lint.py --kind pr` on
`$SCRATCH/pr-body.md` before code host `pr-create`, and SHALL fix every `ERROR` first.

#### Scenario: Body fails the lint

- **WHEN** the body has no `How to review & test` section or lacks design evidence in `Design analysis`
- **THEN** the skill adds the missing content and lints again before it creates the PR

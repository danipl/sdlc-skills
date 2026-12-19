# pr-description Specification

## Purpose

TBD - created by archiving change sk-36-pr-body-for-reviewers. Update Purpose after archive.

## Requirements

### Requirement: Default PR body for human reviewers

When `{{repo.pr_template}}` does not exist, a skill that creates a PR SHALL write the body with these
sections, in this order: `## Why`, `## What changes`, `## Non-functional impact`,
`## Risks and how to review`, `## How it was tested`, and a last line with the ticket and OpenSpec
change links. The body SHALL describe behavior, not files, and SHALL NOT hold gate result tables or
workflow narration.

#### Scenario: Repository without a PR template

- **WHEN** kickoff creates a PR in a repository with no `{{repo.pr_template}}`
- **THEN** the PR body has the six parts in the fixed order, and `Non-functional impact` says `None` when there is none

#### Scenario: Repository with a PR template

- **WHEN** kickoff creates a PR in a repository with a `{{repo.pr_template}}`
- **THEN** the body fills the template and also has the `Why`, `What changes`, and `Non-functional impact` headings

### Requirement: The linter checks a PR body

`output_lint.py --kind pr` SHALL print an `ERROR` and `RESULT FAIL` when the body has no `Why`,
`What changes`, or `Non-functional impact` heading (level 2 to 4, case ignored), or when one of them
has no text before the next heading. It SHALL apply the writing checks of `--kind artifact`.

#### Scenario: Missing section

- **WHEN** `output_lint.py --kind pr` reads a body with no `## Non-functional impact` heading
- **THEN** it prints `missing 'Non-functional impact' section` and `RESULT FAIL`, and exits with code 1

#### Scenario: Empty section

- **WHEN** the `## Why` heading is followed by the next heading with nothing between
- **THEN** it prints an `ERROR` that the `Why` section is empty, and exits with code 1

#### Scenario: Worked example passes

- **WHEN** `output_lint.py --kind pr` reads the body in `skills/sdlc-config/references/pr-body-example.md`
- **THEN** it prints `RESULT PASS`

### Requirement: Skills lint the PR body before creating the PR

`sdlc-ticket-kickoff` and `sdlc-epic-delivery` SHALL run `output_lint.py --kind pr` on
`$SCRATCH/pr-body.md` before code host `pr-create`, and SHALL fix every `ERROR` first.

#### Scenario: Body fails the lint

- **WHEN** the body has no `What changes` section
- **THEN** the skill adds it and lints again before it creates the PR

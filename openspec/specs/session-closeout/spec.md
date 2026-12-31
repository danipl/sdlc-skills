# session-closeout Specification

## Purpose

TBD - created by archiving change sk-105-unified-session-closeout. Update Purpose after archive.

## Requirements

### Requirement: Unified session close-out tears down test stack and removes research folder

When the user finishes a session (`"close the session"`, `"close it"`, `"the work is finished"`, or
synonyms) in `sdlc-ticket-kickoff` Phase 6 or `sdlc-pr-review` close-out, the skill SHALL:
1. Stop any local test environment started by this checkout via `stack_stop.py`, keeping the
   `foreign_work` critical stop for processes not started by this checkout.
2. Delete the entire `{{research.dir}}` (default `.agents/research/`) folder if it exists.

#### Scenario: Running checkout-owned stack and research folder exist

- **WHEN** the user says `"close the session"` after implementation and both a checkout-owned test stack and `.agents/research/` exist
- **THEN** the skill stops the stack via `stack_stop.py` and deletes `.agents/research/` before publishing or landing

#### Scenario: Foreign process owns a port

- **WHEN** `stack_stop.py` detects a process not started by this checkout
- **THEN** the skill stops with critical category `foreign_work` and asks before stopping it

### Requirement: Session close-out is state-aware for PR creation versus landing

During session close-out, the skill SHALL route by integration mode and PR state: in `pr` mode with
no PR yet, push, create the PR (`Closes #<n>`), and set related tickets to `review`; in `pr` mode
with an approved open PR, or in `direct` mode, archive OpenSpec, merge or squash onto
`{{repo.default_branch}}`, and run `close-done` on related tickets.

#### Scenario: Close-out in PR mode with no open PR

- **WHEN** the user says `"the work is finished"` in `pr` mode and no PR exists yet for the branch
- **THEN** the skill pushes the branch, creates the PR with `Closes #<n>`, and sets the ticket stage to `review` without closing the ticket prematurely

#### Scenario: Close-out in PR mode with approved open PR

- **WHEN** the user says `"close it"` in `pr` mode and an approved PR is open
- **THEN** the skill archives OpenSpec, merges the PR, and runs `close-done` on related tickets

### Requirement: Closing the last open subtask automatically closes the parent epic

Whenever `close-done` closes one or more tickets during close-out or landing, the skill SHALL check
tracker `parent` (and `Part of <EPIC-ID>` in the ticket body). If a parent epic exists, the skill
SHALL list its `children` (and epic task list); when zero open subtasks remain, it SHALL run
`close-done` on the parent epic and report it.

#### Scenario: Last open subtask lands

- **WHEN** `SK-105` is closed via `close-done` and its parent epic `SK-102` has zero remaining open subtasks
- **THEN** the skill runs `close-done` on `SK-102`, verifies it is closed, and reports the closed epic

#### Scenario: Other subtasks remain open

- **WHEN** `SK-103` is closed via `close-done` and its parent epic `SK-102` still has open subtasks `SK-104` and `SK-105`
- **THEN** the skill leaves `SK-102` open

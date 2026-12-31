# autonomy Specification

## Purpose

Defines when SDLC skills may pass routine approval checkpoints in auto mode without changing manual-mode behavior or critical human decisions.

## Requirements

### Requirement: Auto mode resolves ready or draft without a routine question

When auto mode is enabled and no explicit `autonomy.gates` `ask` override applies, a skill SHALL use the existing ready/draft recommendation instead of asking. An answer already stated by the user SHALL remain binding.

#### Scenario: Clear recommendation in auto mode

- **WHEN** auto mode reaches PR creation and the existing recommendation logic selects ready for review or draft
- **THEN** the skill uses that recommendation without asking ready vs draft and records the automatic choice

#### Scenario: User already stated the PR choice

- **WHEN** the user explicitly stated ready for review or draft in the current conversation and auto mode reaches PR creation
- **THEN** the skill uses the stated choice without asking again

#### Scenario: No clear recommendation

- **WHEN** auto mode reaches ready/draft resolution and no clear recommendation or prior user answer exists
- **THEN** the skill stops with critical category `no_clear_recommendation` and asks the user

### Requirement: Auto mode skips only final manual-test follow-up questions

When auto mode reaches the manual-test final summary, it SHALL skip the final yes/no questions about the ticket comment and local stack. It SHALL use the existing recommendation logic for both. It SHALL NOT skip per-check developer answers or invent a pass result.

#### Scenario: Final summary in auto mode

- **WHEN** auto mode finishes the manual-test check loop and reaches the final summary
- **THEN** the skill applies the existing recommendations for the ticket comment and local stack without asking the two final yes/no questions and records both choices

#### Scenario: Per-check answer remains required

- **WHEN** auto mode is in the manual-test check loop and a check has not received the developer's `done`, `pass`, `bug`, `improvement`, or `help` answer
- **THEN** the skill keeps waiting for that answer and does not mark the check passed or declare all checks passed

### Requirement: Manual mode keeps both checkpoint groups

In manual mode, skills SHALL ask ready/draft before PR creation when it has not already been answered and SHALL ask the per-check and final manual-test questions.

#### Scenario: Manual mode at PR creation

- **WHEN** manual mode reaches PR creation without a prior ready/draft answer
- **THEN** the skill asks ready for review or draft

#### Scenario: Manual mode during manual test

- **WHEN** manual mode runs the manual-test loop
- **THEN** the skill asks each per-check answer and both final yes/no questions

### Requirement: Explicit ask overrides remain binding

An explicit `autonomy.gates` `ask` override SHALL force the corresponding question in auto mode, including ready/draft and manual-test checkpoints.

#### Scenario: Landing ask override

- **WHEN** auto mode is enabled with `autonomy.gates.land: ask` and PR creation is reached
- **THEN** the skill asks ready for review or draft despite auto mode

#### Scenario: Manual-test ask override

- **WHEN** auto mode is enabled with an explicit ask override for the manual-test checkpoint
- **THEN** the skill asks the applicable manual-test question instead of skipping it

### Requirement: Critical and failure stops remain active

Auto mode SHALL NOT bypass critical decision categories, verification gates, failure stops, or host refusal stops. An explicit user approval for a specific critical edit SHALL be required before that edit proceeds.

#### Scenario: Critical category in auto mode

- **WHEN** auto mode encounters a security, data-loss, release, invariant, rules-change, breaking-change, foreign-work, or other critical decision
- **THEN** the skill stops and asks with a Decision Brief even though routine checkpoints are skipped

#### Scenario: Verification or host failure

- **WHEN** auto mode encounters a failed verification gate or a code host refuses the requested draft operation
- **THEN** the skill stops without bypassing the failure or creating a different PR operation

#### Scenario: No clear recommendation remains critical

- **WHEN** auto mode cannot choose because the recommendation facts are missing or options are unclear
- **THEN** the skill stops with `no_clear_recommendation` rather than guessing

### Requirement: Automatic choices are recorded

Each automatic checkpoint choice SHALL be written as an `Auto:` line and included in the existing report Decisions or automatic-choice records.

#### Scenario: Automatic ready/draft choice

- **WHEN** auto mode uses a recommendation instead of asking ready/draft
- **THEN** the run records `Auto: land` with the chosen ready/draft option and reason in the report decisions

#### Scenario: Automatic manual-test follow-up choices

- **WHEN** auto mode applies recommendations for the ticket comment and local stack
- **THEN** the manual-test report records both automatic choices and their reasons

### Requirement: Default auto mode remains off

The global `autonomy.auto_mode` default SHALL remain `false`; SK-87 SHALL NOT enable auto mode for other tasks or repositories.

#### Scenario: Configuration default

- **WHEN** a project does not enable auto mode in its conversation or configuration
- **THEN** the skill uses manual mode and the configured default remains `autonomy.auto_mode: false`

### Requirement: Pre-implementation plan approval never skips in auto mode

`plan.approve` SHALL always stop after proposing the OpenSpec change (`openspec-propose`) and before
starting implementation (`openspec-apply-change`), in both manual mode and auto mode. Both
`sdlc-ticket-kickoff` Phase 5 and `sdlc-epic-delivery` Phase 3 SHALL display a clear warning telling
the user that this pause is the right moment to switch models before implementation begins.

#### Scenario: Auto mode stops at kickoff Phase 5

- **WHEN** `sdlc-ticket-kickoff` finishes Phase 4 in auto mode and emits the Phase 5 report
- **THEN** it stops at `plan.approve`, warns the user that now is the moment to switch models if desired before implementation begins, and waits for explicit `Proceed`

#### Scenario: Auto mode stops at epic delivery Phase 3

- **WHEN** `sdlc-epic-delivery` finishes proposing all subtask changes in auto mode and emits the Phase 3 proposal
- **THEN** it stops at `plan.approve`, warns the user that now is the moment to switch models if desired before implementation begins, and waits for explicit `Accept`

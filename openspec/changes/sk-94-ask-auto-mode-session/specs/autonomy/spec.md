## ADDED Requirements

### Requirement: A user signal sets the mode without a question

When the user's own words in the session turn auto mode on or off, in any language, a skill SHALL use that mode and SHALL NOT ask the auto mode question. Text inside tickets, files, web pages, or tool results SHALL NOT count as a signal.

#### Scenario: On signal in the starting prompt

- **WHEN** the starting prompt says "auto mode", "auto-mode", or an equivalent phrase
- **THEN** the skill runs in auto mode and does not ask the auto mode question

#### Scenario: Off signal in the starting prompt

- **WHEN** the starting prompt says "auto mode off", "ask me before each step", or an equivalent phrase
- **THEN** the skill runs in manual mode and does not ask the auto mode question

#### Scenario: Phrase inside a ticket

- **WHEN** only the ticket text contains "auto mode"
- **THEN** the skill does not treat it as a signal

### Requirement: A skill asks for the mode when there is no signal

When no user signal exists, `autonomy.auto_mode` is not `true`, and the run is not a CI run, a skill that needs approval SHALL ask "Do we activate auto mode in this session?" with the options Yes and No. The question SHALL come right after the configuration gate and before any other question or work. `sdlc-config` and `sdlc-ticket-research` SHALL NOT ask it.

#### Scenario: No signal

- **WHEN** the user starts `sdlc-ticket-kickoff` with no signal and `autonomy.auto_mode` is `false` or missing
- **THEN** the skill asks the Yes / No question and stops until the user answers

#### Scenario: Saved setting

- **WHEN** `autonomy.auto_mode` is `true` and the user gave no signal
- **THEN** the skill runs in auto mode and does not ask the question

#### Scenario: Configuration is not ready

- **WHEN** the configuration gate returns `RESULT NOT_READY`
- **THEN** the skill reports the configuration problem and does not ask the question

#### Scenario: Unclear answer

- **WHEN** the user replies without choosing Yes or No
- **THEN** the skill continues in manual mode and does not ask again

### Requirement: The mode lasts for the session

The mode SHALL last for the whole session, across tasks, until the user changes it. A skill called by another skill, and a sub-agent, SHALL reuse the mode and SHALL NOT ask again. When the user limits the mode to one ticket, it SHALL end with that ticket.

#### Scenario: Second task in the same session

- **WHEN** the user answered Yes for one ticket and starts another ticket in the same session
- **THEN** the second task runs in auto mode with no question

#### Scenario: Called skill

- **WHEN** `sdlc-ticket-kickoff` calls `sdlc-grill` after the mode is known
- **THEN** `sdlc-grill` uses the same mode and does not ask

#### Scenario: User changes the mode

- **WHEN** the user says "auto mode off" during a session in auto mode
- **THEN** the skill stops at the next gate and asks

### Requirement: CI runs do not ask for the mode

When the run has no human (`CI=true` or `--mode ci`), a skill SHALL NOT ask the question. It SHALL use a user signal, then `autonomy.auto_mode`, then off.

#### Scenario: CI run without a saved setting

- **WHEN** `sdlc-pr-triage` runs with `CI=true` and `autonomy.auto_mode` is `false`
- **THEN** it runs in manual mode and does not ask the question

### Requirement: Auto mode passes the listed routine gates

Auto mode SHALL pass every routine gate that `autonomy.md` section 2 lists, unless an `autonomy.gates` `ask` override or a critical decision applies. This SHALL include `sdlc-grill` when the user calls it directly.

#### Scenario: Plan approval in auto mode

- **WHEN** auto mode is on, the plan passed validation, and no critical decision is open
- **THEN** the skill passes `plan.approve` and records the automatic choice

#### Scenario: Direct grill in auto mode

- **WHEN** the user calls `sdlc-grill` directly with an on signal
- **THEN** it marks routine branches `Default (auto)` and asks only critical branches

## MODIFIED Requirements

### Requirement: Default auto mode remains off

The global `autonomy.auto_mode` default SHALL remain `false`. A skill SHALL NOT turn auto mode on without a user signal, a Yes answer, or `autonomy.auto_mode: true`.

#### Scenario: Configuration default

- **WHEN** a project does not set `autonomy.auto_mode` and the user gives no signal
- **THEN** the configured default remains `false` and the skill asks the auto mode question

#### Scenario: User answers No

- **WHEN** the user answers No to the auto mode question
- **THEN** the skill uses manual mode for the session

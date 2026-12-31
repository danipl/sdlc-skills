## ADDED Requirements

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

# openspec-routing Specification

## Purpose

TBD - created by archiving change sk-104-model-switch-stop-openspec-routing. Update Purpose after archive.

## Requirements

### Requirement: SDLC skills route OpenSpec stages through companion skills with CLI fallback

Whenever OpenSpec is enabled, SDLC skills SHALL route each OpenSpec lifecycle stage through the
matching installed companion skill (`openspec-explore`, `openspec-propose`, `openspec-apply-change`,
`openspec-verify-change`, `openspec-archive-change`), and SHALL fall back to the `openspec` CLI
steps documented in `skills/sdlc-config/references/openspec.md` when a companion skill is not
installed.

#### Scenario: Planning routes through openspec-propose

- **WHEN** `sdlc-ticket-kickoff` Phase 4 or `sdlc-epic-delivery` Phase 3 creates a change
- **THEN** it follows `openspec-propose` when installed, or falls back to `openspec new change` and `openspec instructions` per `openspec.md`

#### Scenario: Implementation and verification route through apply and verify skills

- **WHEN** `sdlc-ticket-kickoff` Phase 5.5, `sdlc-epic-delivery` Phase 4, or `sdlc-pr-review` implements or verifies a change
- **THEN** implementation follows `openspec-apply-change` and verification/review follows `openspec-verify-change` when installed, falling back to `openspec validate --strict` and manual reconciliation when not installed

#### Scenario: Archiving routes through openspec-archive-change

- **WHEN** `sdlc-epic-delivery` Phase 4, `integration-pr.md`, or `integration-direct.md` archives a completed change
- **THEN** it follows `openspec-archive-change` when installed, or falls back to `openspec archive "<change>" --yes` and `openspec validate --specs`

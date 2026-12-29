# Proposal

**Ticket:** [SK-72](https://github.com/danipl/sdlc-skills/issues/72) — C1.2 SKILL: Pilot — compress and phase-split `sdlc-ticket-kickoff` with before/after evals
`skip_specs: true` — internal skill structure and wording; ticket kickoff behavior, gates, and report format stay identical.

## Why

`skills/sdlc-ticket-kickoff/SKILL.md` is the largest skill in the repository (496 lines, ~6.3k tokens, 1,031-char description). Together with Step 0 it loads ~18.2k tokens at startup, including implementation and close-out instructions during analysis and analysis instructions during implementation.

## What Changes

### In Scope
- Rewrite `skills/sdlc-ticket-kickoff/SKILL.md` as a thin router (`<=180` lines) in structured terse agent-first Markdown:
  - Keep YAML frontmatter (description `<=500` chars), `Part: Define, Execute · Guards: ...` line, Step 0 gate, core invariants, gate ids, `ticket-decisions.md` link, `confirmed_decision` reference, `output_lint.py --kind pr` reference, and Phase 0 resume router inline.
  - Remove the Mermaid flowchart and verbose narrative prose.
  - Place explicit `MUST read references/<phase>.md before ...` triggers at every phase boundary.
- Split phase details and report templates into focused files under `skills/sdlc-ticket-kickoff/references/` (`analyze-and-plan.md`, `implement-and-close.md`, `kickoff-report.md`) so analysis sessions do not load close-out instructions.
- Remove `sdlc-ticket-kickoff` from `SKILL_LINES_BASELINE` and `DESCRIPTION_BASELINE` in `test/check_skills.py`.
- Measure startup token load before and after (target `>=45%` reduction) and run `test/evals/run_evals.py --backend claude --skill sdlc-ticket-kickoff` to verify config gate, approval gate, and report lint compliance.

### Out of Scope
- Migrating the other 12 skills (handled in SK-73 through SK-75).
- Changing any approval gate (`research`, `decision`, `plan.approve`, `design.blast_radius`, `land`) or `confirmed_decision` handling.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layers `SKILL`, `TEST`: updates `skills/sdlc-ticket-kickoff/SKILL.md`, adds `skills/sdlc-ticket-kickoff/references/{analyze-and-plan,implement-and-close,kickoff-report}.md`, and updates `test/check_skills.py`.
- Builds on SK-71 (`sdlc_config.py ready` dynamic context manifest and `SKILL_LINES_BASELINE` ratchet).

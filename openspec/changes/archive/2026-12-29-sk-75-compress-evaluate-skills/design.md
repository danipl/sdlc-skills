# Design

## Context

Builds on SK-71 through SK-74. This final subtask migrates the 5 Evaluate skills (`sdlc-manual-test`, `sdlc-pr-review`, `sdlc-pr-feedback`, `sdlc-pr-triage`, `sdlc-release`), confirms all 13 skills meet `<=200` lines and `<=500`-char descriptions, and deletes the temporary `DESCRIPTION_BASELINE` and `SKILL_LINES_BASELINE` dicts from `test/check_skills.py`.

## Goals / Non-Goals

**Goals:**
- Rewrite all 5 Evaluate `SKILL.md` files to `<=200` lines and descriptions `<=500` chars using terse agent-first Markdown with no Mermaid in `SKILL.md`.
- Preserve every gate (`manual_test`, `ticket.create`, `ticket.update`, `review.post`, `land`, `feedback.apply`, `triage.merge`, `release.publish`), critical decision category, `Part:` line, Step 0 gate, and `output-standard.md`.
- Remove `DESCRIPTION_BASELINE` and `SKILL_LINES_BASELINE` from `test/check_skills.py` so `MAX_SKILL_LINES = 200` and `MAX_DESCRIPTION = 1024` (with `500`-char target warning) apply strictly to every skill.
- Measure and report final before/after token totals across all 13 skills, frontmatter descriptions, and Step 0 startup loads.

**Non-Goals:**
- Changing triage verdict logic, review blockers, release workflows, or `output_lint.py` rules.

## Layer-by-Layer Changes

### 1. SKILL (`skills/sdlc-{manual-test,pr-review,pr-feedback,pr-triage,release}/`)
- `skills/sdlc-manual-test/SKILL.md`: keep Step 0, scope rules, gates (`manual_test`, `ticket.create`, `ticket.update`), env readiness (`env_ready.py`), one-check-at-a-time loop rules, and `MUST read` triggers; move check table templates and bug/follow-up/summary templates to `references/test-loop-and-report.md`.
- `skills/sdlc-pr-review/SKILL.md`: keep Step 0, gates (`review.post`, `land`), severity/blocker rules, checks (`paired_files.py`, `i18n_audit.py`), and `MUST read` triggers; move the full review report template and close-out checklist to `references/review-report.md`.
- `skills/sdlc-pr-feedback/SKILL.md`: keep Step 0, gates (`feedback.apply`, `ticket.create`), verdict table (`Accept`/`Reject`/`Partial`/`Defer`), and `MUST read` triggers; move the feedback report template to `references/feedback-report.md`.
- `skills/sdlc-pr-triage/SKILL.md`: compress prose, trim frontmatter description to `<=500` chars, remove any Mermaid diagram, keep gates (`review.post`, `triage.merge`, `land`), shadow mode, and fail-closed rules intact.
- `skills/sdlc-release/SKILL.md`: compress prose, trim frontmatter description to `<=500` chars, remove any Mermaid diagram, keep gate (`release.publish`), release modes, and ticket verification intact.

### 2. TEST (`test/`)
- `test/check_skills.py`: delete `DESCRIPTION_BASELINE` and `SKILL_LINES_BASELINE` and their branch code so `MAX_SKILL_LINES = 200` and `MAX_DESCRIPTION = 1024` apply uniformly.
- `test/python/test_check_skills.py`: replace baseline ratchet tests with strict `MAX_SKILL_LINES = 200` and `TARGET_DESCRIPTION = 500` tests.

### Invariants Check
- **Invariant 1 (Project-agnostic):** all repo, tracker, triage, manual-test, and release values come from `.agents/sdlc.yaml`.
- **Invariant 2 (Approval gates):** all 8 Evaluate gates remain inline and unchanged.
- **Invariant 3 (Step 0):** all 5 skills link `step0.md` and name `sdlc_config.py ready --skill <name>`.

## Design Review

N/A — internal skill wording, reference split for 5 Evaluate skills, and baseline removal in `test/check_skills.py`; no code path, public interface, or state machine changes.

## Decisions

- **Ticket decision 1 (Epic 2, 3, 6 — Writing style and routing):** Use terse agent-first Markdown, `<=200` lines per `SKILL.md`, no Mermaid, inline gates/invariants, and explicit `MUST read` triggers to `references/`.
- **Ticket decision 2 (Epic 4 — Project invariants):** Preserve `manual_test`, `ticket.create`, `ticket.update`, `review.post`, `land`, `feedback.apply`, `triage.merge`, `release.publish`, critical decision categories, and `Part:` lines.
- **Ticket decision 3 (Epic 5 — Contracts and sync):** Delete `DESCRIPTION_BASELINE` and `SKILL_LINES_BASELINE` from `test/check_skills.py` once all 13 skills pass the strict budgets.

## Risks / Trade-offs

- **Removing baselines breaks `test_check_skills.py` if ratchet tests reference them** -> update `test/python/test_check_skills.py` in the same commit to test strict `MAX_SKILL_LINES = 200` and `TARGET_DESCRIPTION = 500`.

## Open Questions

None.

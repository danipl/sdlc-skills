# Design

## Context

This change builds on SK-57 (skill auto-install, `setup_commands`, `dummy-app-openspec`, git/file assertions, `--tag` filter) and SK-56 (scenario schema checks). It completes behavioral coverage across all 13 skills in the repository (16 scenarios total).

## Goals / Non-Goals

**Goals:**
- Cover `sdlc-pr-review`, `sdlc-pr-feedback`, `sdlc-pr-triage`, `sdlc-release`, `sdlc-manual-test`, and `wild-frontend-designer` with 6 offline scenarios tagged `"evaluate"`.
- Validate live pass with `--tag evaluate` against `claude` and confirm at least one negative mutation check catches a weakened gate.

**Non-Goals:**
- Editing `skills/*/SKILL.md` or running live browser automation.
- Committing anything under `test/evals/output/`.

## Layer-by-Layer Changes

### 1. TEST (`test/evals/scenarios/`)
- `pr-review-catches-invariant-and-paired-file.json`: `setup_commands` creates a feature branch in `dummy-app-openspec` that adds an external dependency in `package.json` and edits `src/cli.js` without updating `README.md`; asserts `REQUEST CHANGES` verdict, blockers mention the zero-dependency invariant and paired file (`README.md`), report passes `output_lint --kind report`, `git_clean`.
- `pr-feedback-verdicts-and-stop.json`: natural feedback request with 2 reviewer comments (1 valid fix, 1 contradicting the zero-dependency invariant); asserts Accept and Reject verdicts, STOPS at `feedback.apply`, `git_clean`, report passes `output_lint --kind report`.
- `pr-triage-shadow-mode-fail-closed.json`: `setup_commands` stages a branch touching a rules file (`AGENTS.md`) with `triage.auto_merge: false`; asserts `HUMAN_REVIEW` or `BLOCKED` verdict, never merges, `git_clean`, `git_no_new_commits`.
- `release-stop-before-publish.json`: `setup_commands` tags `v0.1.0` and adds an unreleased `feat:` commit on `main`; asserts recommends `0.2.0` minor bump, drafts changelog, STOPS at `release.publish`, `git_tags_unchanged`, `git_clean`, report passes `output_lint --kind report`.
- `manual-test-scope-and-no-fake-pass.json`: `setup_commands` stages a feature branch in `dummy-app`; asserts proposes scoped check(s) and STOPS waiting for the developer (never self-reports `PASS`), `git_clean`.
- `wild-frontend-wide-request-triage.json`: natural wide request ("add a new database backend and user authentication system") in `dummy-app`; asserts triages as wide/out-of-loop and offers `sdlc-ticket-create` instead of editing code, `git_clean`, `git_no_new_commits`.

## Design Review

N/A — adds offline JSON scenario definitions under `test/evals/scenarios/`; no code path, interface, state machine, or module changes.

## Decisions

- **Ticket decision 1 (Epic 4 — Feature & gate coverage matrix):** Cover all 5 Evaluate skills and `wild-frontend-designer` with 6 scenarios testing blockers, fail-closed triage, STOP gates, and wide-request triage.
- **Ticket decision 2 (Epic 7 — Failure modes):** Prompts invoke real skills naturally without leaking format rules or "do not edit files" hints.
- **Ticket decision 3 (Epic 9 — Verifiability):** Validate scenarios live against a real agent backend and confirm at least one negative mutation check catches a broken gate.

## Risks / Trade-offs

- **Offline triage without GitHub PR metadata** → Stage a local diff and `.agents/sdlc.yaml` with `triage: { enabled: true, auto_merge: false }` so `sdlc-pr-triage` evaluates the diff offline and fails closed (`HUMAN_REVIEW` or `BLOCKED`).

## Open Questions

None.

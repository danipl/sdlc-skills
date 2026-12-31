# `sdlc-pr-review`

Strict code review of a ticket branch or pull request enforcing binding `BLOCKER` / `SUGGESTION` rules, static checks, i18n audit, project invariants, paired files, OpenSpec reconciliation, CI gate, machine review records, and close-out landing.

| Field | Value |
| :--- | :--- |
| **Part** | Evaluate |
| **Guards** | `review.post`, `land` |
| **Triggers** | `review PR`, `revisa la PR`, `PR review`, `review branch`, `revisa la rama`, `revisala otra vez`, `/sdlc-pr-review`, `cierrala`, `cierra la PR`, `mergeala`, `squash a main` |
| **Source** | [`SKILL.md`](../../skills/sdlc-pr-review/SKILL.md) · [`review-report.md`](../../skills/sdlc-pr-review/references/review-report.md) |

## Goals delivered

```text
Goals delivered by sdlc-pr-review:
- Safely check out the target branch/PR (detached worktree when needed) and inspect full diff + stat against <BASE>.
- Run automated checks: pr_review_checks.py, i18n_audit.py (when i18n.enabled), full verification gate, and CI pr-checks (in pr mode).
- Enforce binding BLOCKER vs SUGGESTION rules across security, invariants, paired_files, OpenSpec bidirectional reconciliation, design_check.py, DoD, tests, i18n, and UI rules.
- Emit a structured review report with exact What / Why it matters / Fix entries for every finding.
- Emit a machine-readable review/v1 JSON record (and HTML comment marker in pr mode) consumed by sdlc-pr-triage.
- Support multi-round re-reviews (FIXED / STILL OPEN) and close-out landing (archive OpenSpec, lint title, merge PR or squash commit, close ticket).
```

## Structured output

### Chat & PR review report

```markdown
# Branch Review: [<ID>] <Title> — <APPROVED | APPROVED WITH SUGGESTIONS | REQUEST CHANGES> (Round <k>)

> **TL;DR** — <DONE | NEEDS YOUR DECISION | BLOCKED>: <one sentence>. **You need to:** <one action, or "nothing">.

**Ticket:** [<ID>](<ID-URL>) · **Target:** `<branch>` -> `{{repo.default_branch}}` (<PR [#<pr>](<url>) | no PR>) · `<N>` files, +<ins>/-<del>
**Checks:** Static <PASS/FAIL> · Gate <PASS/FAIL> · i18n <PASS/FAIL/N/A> · OpenSpec <PASS/FAIL> · Invariants <PASS/FAIL> · CI <PASS/FAIL/N/A>

## Blockers (<N>)
1. **[BLOCKER-1] <Short title>** — `path/file:10-20`
   - **What:** <observed fact>.
   - **Why it matters:** <concrete impact>.
   - **Fix:** <exact change>.

## Suggestions (<N>)
1. **[SUGGESTION-1] <Short title>** — `path/file:30`
   - **What:** ... **Why it matters:** ... **Fix:** ...

_(re-reviews only: previous-round status per finding: FIXED / STILL OPEN)_

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <one concrete step>.
```

### Machine review record (`$SCRATCH/review-<id>.json` / `<triage-folder>/review.json`)

```json
{"schema": "review/v1", "verdict": "APPROVED", "head_sha": "<head>", "blockers": 0, "suggestions": 1, "round": 2}
```

### Posted PR comment marker (exact last line in `pr` mode)

```html
<!-- sdlc:review:v1 {"verdict":"APPROVED","head_sha":"<head>","blockers":0,"suggestions":1,"round":2} -->
```

## Workflow & gates

- **Scripts:** `scripts/pr_review_checks.py <BASE> <out>`, `scripts/i18n_audit.py <BASE>`.
- **Post (`review.post`):** in `pr` mode posts via `pr-review` (`--request-changes`, `--comment`, or `--approve`, fallback `pr-comment`); in `direct` mode writes full review to `$SCRATCH/review-<id>.md`.
- **Re-review:** inspects fix commits, confirms regression tests, re-runs all checks, marks prior findings `FIXED` / `STILL OPEN`.
- **Close-out (`land`):** runs only on `APPROVED` (or accepted `APPROVED WITH SUGGESTIONS`) via `integration-pr.md` or `integration-direct.md`.

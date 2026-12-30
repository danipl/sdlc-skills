---
name: sdlc-pr-feedback
description: "Evaluate and address code review or PR comments on a ticket branch ('review feedback', 'PR feedback', 'address the review', 'revisa el feedback', '/sdlc-pr-feedback', or pasted comments). Verifies each point against real code, living specs, project rules, and the OpenSpec change, assigns ACCEPT/REJECT/PARTIAL/DEFER verdicts, waits for approval (feedback.apply), then updates OpenSpec, fixes, verifies, and commits. Not for reviewing a PR (sdlc-pr-review)."
user-invocable: true
triggers:
  - "review feedback"
  - "pr feedback"
  - "pull request review"
  - "analyze review"
  - "revisa el feedback"
  - "comentarios de la review"
  - "reviewer feedback"
  - "reviewer comments"
  - "address review"
  - "/sdlc-pr-feedback"
metadata:
  language_policy: "Analysis, code, plans, and commits in project.artifact_language"
---

# SDLC PR Feedback

Part: Evaluate · Guards: `feedback.apply` · [Principles](../sdlc-config/references/principles.md)

## Step 0 (mandatory, before anything else)

Follow [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md):
1. Run `python3 -I <config>/scripts/sdlc_config.py ready --skill sdlc-pr-feedback`. If `NOT_READY`, stop and hand off to `sdlc-config`.
2. Load only files listed in `LOAD:` lines from `ready`.
3. Follow [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md).

Input: pasted comments, linter summary, `sdlc-pr-review` findings, or PR comments (`code-host.md` `pr-comments`). In `direct` mode, apply on the local ticket branch and never push or open a PR.

## Invariants & verdicts

- **Guilty until proven innocent:** verify every point against real code, types, callers, `openspec/specs/`, `{{rules.*}}`, and `openspec/changes/<change>/` before agreeing.
- **No edits before approval (gate `feedback.apply`):** do not modify code, specs, or commits during analysis.
- **Plan changes need a decision:** a valid point that contradicts a confirmed decision in `design.md` or changes scope keeps its verdict (`ACCEPT`/`PARTIAL`) and is marked `Plan change: needs your decision` (critical `confirmed_decision`/`scope_change` — ask via [`../sdlc-config/references/decision-brief.md`](../sdlc-config/references/decision-brief.md) even in auto mode).

| Verdict | Meaning | Action |
| :--- | :--- | :--- |
| `ACCEPT` | Technically right, fits architecture & scope | Apply as suggested |
| `REJECT` | Wrong, false assumption, regression, or breaks rules/specs | Exclude with technical evidence |
| `PARTIAL / DEVIATE` | Valid concern, flawed fix | Apply adapted fix |
| `DEFER` | Valid idea, out of scope (`proposal.md` Out of Scope) | Exclude now; offer `sdlc-ticket-create` |

## Workflow

1. **Phase 1 — Split:** split feedback into numbered points (`Point 1`, `Point 2`, ...) noting files, lines, and core concern.
2. **Phase 2 — Verify:** load active OpenSpec change (`ls -d openspec/changes/*/ | grep -i "<id>-"`: `proposal.md`, `design.md`, delta `specs/`, `tasks.md`; else note `N/A` and check living specs only). Check every point against scope, decisions, delta specs, `{{rules.invariants}}`, `{{rules.paired_files}}`, `{{i18n.rule}}`, and `{{rules.ui}}`.
3. **Phase 3–4 — Report & STOP (gate `feedback.apply`):** **MUST read** [`references/feedback-report.md`](references/feedback-report.md) section 1 before writing the analysis report. Write it to `$SCRATCH/sdlc-pr-feedback-report.md`, lint with `output_lint.py --kind report`, fix every `ERROR`, send that exact file verbatim as the reply, and wait for approval (in auto mode, apply `ACCEPT`/`PARTIAL` and file `DEFER` tickets via `ticket.create` unless any point is `Plan change: needs your decision`).
4. **Phase 5 — Update OpenSpec, fix, verify, commit:** **MUST read** [`references/feedback-report.md`](references/feedback-report.md) section 2 for the post-approval steps and resolution report template.

# Skill Documentation

Reference documentation for all 13 skills in `sdlc-skills`, organized by lifecycle part (`Define`, `Execute`, `Evaluate`). Each page puts the skill's **goals delivered** and **structured output** directly inside code blocks.

## Lifecycle overview

| Skill | Part | Primary goals delivered | Structured outputs |
| :--- | :--- | :--- | :--- |
| [`sdlc-config`](sdlc-config.md) | Define | Generate/update `.agents/sdlc.yaml`, audit tool readiness via doctor, configure PR triage | `.agents/sdlc.yaml`, `# SDLC Config:` report, `# SDLC Doctor:` report |
| [`sdlc-grill`](sdlc-grill.md) | Define | Stress-test an idea across 12 dependency-ordered branches before creating a ticket or plan | `# Decision Record:` report |
| [`sdlc-ticket-create`](sdlc-ticket-create.md) | Define | Create verified, unassigned tickets/epics/subtasks and close tickets cleanly | Ticket `body.md`, `# Ticket Created:` report, `# Epic Created:` report |
| [`sdlc-ticket-research`](sdlc-ticket-research.md) | Define | Produce a read-only Context Brief covering history, current code, impact, risks, and open questions | `.agents/research/<id>.md` (`# Ticket Research:` Context Brief) |
| [`sdlc-ticket-audit`](sdlc-ticket-audit.md) | Define | Audit an existing ticket/epic against code and specs: keep/update/close + sizing | `# Ticket Audit:` report |
| [`sdlc-ticket-kickoff`](sdlc-ticket-kickoff.md) | Define, Execute | Resume, branch, align, write/validate OpenSpec change, implement, verify, and land one ticket | Phase 0 resume table, OpenSpec change files, `# Ticket Analysis:` report |
| [`sdlc-epic-delivery`](sdlc-epic-delivery.md) | Define, Execute | Clarify an entire epic upfront, propose OpenSpec waves, build locally, and publish once | `# Epic Proposal:` report, `# Epic delivered:` report |
| [`sdlc-manual-test`](sdlc-manual-test.md) | Evaluate | Run a guided hands-on verification loop on a finished branch with local stack prep | Environment card, Check prompt & results table, `# Manual Test:` report |
| [`sdlc-pr-review`](sdlc-pr-review.md) | Evaluate | Enforce strict BLOCKER/SUGGESTION review, emit machine review record, and close out | `# Branch Review:` report, `review/v1` JSON + HTML marker |
| [`sdlc-pr-triage`](sdlc-pr-triage.md) | Evaluate | Decide `AUTO_MERGE`, `HUMAN_REVIEW`, or `BLOCKED` via 4 fail-closed layers | `triage.json` (`triage/v1`), generated `triage.md` |
| [`sdlc-pr-feedback`](sdlc-pr-feedback.md) | Evaluate | Verify each review comment, assign verdicts, update OpenSpec, fix, and commit | `# Review Feedback Analysis:` report, `# Review Feedback Resolved:` report |
| [`sdlc-release`](sdlc-release.md) | Evaluate | Verify branch state, pick semver bump, draft changelog, publish, verify, and close tickets | `# Release Ready:` report, `# Release Published:` report |
| [`wild-frontend-designer`](wild-frontend-designer.md) | Execute, Evaluate | Run a live screen-by-screen UI polish loop ending in one umbrella ticket and landing | Phase 2 short change report, `# Visual Review:` report |

## Shared output standard

Every chat report produced by these skills follows [`skills/sdlc-config/references/output-standard.md`](../../skills/sdlc-config/references/output-standard.md) and is linted with `output_lint.py`.

```text
Shared output contract (all chat reports):
- Line 1: # <Report type>: <Subject>
- TL;DR:  > **TL;DR** — <DONE | NEEDS YOUR DECISION | BLOCKED | FAILED | IN PROGRESS>: <one sentence>. **You need to:** <one action, or "nothing">.
- Facts:  Compact key/value Markdown table
- Body:   Only applicable analysis sections (omit unused optional sections; no N/A filler)
- Footer: ## Decisions table (Decision | Made by | Where)
- End:    **Next step:** <action>  OR  **Recommendation:** <option> — <reason>
```

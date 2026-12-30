# PR Feedback — Report Templates & Apply Steps

## 1. Phase 3: Analysis report template

**Mandatory before sending:** write the report to `$SCRATCH/sdlc-pr-feedback-report.md`, lint it with `python3 -I <config>/scripts/output_lint.py --kind report <file>`, fix every `ERROR`, and **output that exact linted report verbatim as your final reply**. Never rewrite or shorten it after the lint. Keep the `> **TL;DR** — <STATUS>:` line, and end with `**Recommendation:** <1 | 2> — <reason>` with an em-dash (`1 — Point 1 fixes…`, never `1. Point 1 fixes…`).

For the chat analysis and resolution reports, omit optional analysis sections that do not apply instead of printing `N/A`; keep `TL;DR`, required facts, `## Decisions`, and the final `Next step` or `Recommendation` line.

```markdown
# Review Feedback Analysis: [<ID>] <Title>

> **TL;DR** — NEEDS YOUR DECISION: <one sentence>. **You need to:** <one action, or "nothing">.

## Overview
<1-2 sentences: feedback source and overall assessment.>

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Summary>](<ID-URL>) |
| **Branch** | `<branch>` (<PR [#<pr>](<url>) / no PR>) |
| **OpenSpec Change** | `openspec/changes/<change>/` (or `N/A — <reason>`) |

| # | Topic | File / Area | Verdict | Impact |
| :--- | :--- | :--- | :--- | :--- |
| 1 | <summary> | `path/file` | `ACCEPT` / `REJECT` / `PARTIAL` / `DEFER` | Low / Medium / High / Critical |

## Point by point
### Point 1: <title>
- **Reviewer says:** <request>.
- **Code today:** <behavior with file links>.
- **Plan says:** <proposal/design/spec link or "Not covered by the plan">.
- **Plan change:** `None` / `Updates <file>` / `Needs your decision — <decision>`.
- **Assessment:** <reasoning and trade-offs>.
- **Verdict:** `ACCEPT` | `REJECT` | `PARTIAL / DEVIATE` | `DEFER`
- **Resolution:** <exact planned change or why none>.

## Implementation & verification plan
- Files (`[MODIFY]` / `[NEW]`), ordered steps, verification gate commands, manual checks (if visible).
- **OpenSpec plan updates:** table `File | Change`.
- **Decisions needed:** one Decision Brief per `Needs your decision` point, or `None`.

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

## Awaiting your approval
1. **Approve the full plan:** update OpenSpec, then apply every accepted point.
2. **Adjust / cherry-pick:** name points to include, change, or drop.

**Recommendation:** <1 | 2> — <one-sentence reason>.
```

## 2. Phase 5: Apply & resolution report

1. Update OpenSpec first (`openspec-update-change`: `tasks.md` new `- [ ]` tasks, `design.md`/`specs/`/`proposal.md` as needed) and run `openspec validate "<change>" --strict`. Stop and ask if a fix expands approved scope.
2. Apply changes in `{{layers}}` order, ticking each `- [x]`.
3. Run full verification gate; confirm zero open tasks in `tasks.md`.
4. For every `DEFER` point, offer a ticket via `sdlc-ticket-create`.
5. Commit on ticket branch (`{{repo.commit_pattern}}` `Address review feedback`, split by `{{rules.commit_groups}}`). In `pr` mode push and reply on PR; in `direct` mode do not push.
6. Emit `# Review Feedback Resolved: [<ID>] <Title>` report (TL;DR `DONE`, facts table with `Ticket`, `Fix commits`, `Applied`, `Rejected / Deferred`, `OpenSpec Sync`, `Verification Gate`, `## Decisions`, `**Next step:**`). Write, lint, and send it verbatim as in section 1.

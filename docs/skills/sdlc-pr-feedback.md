# `sdlc-pr-feedback`

Evaluate and address code review or PR comments on a ticket branch. Verifies every comment against real code, living specs, project rules, and the active OpenSpec change before applying approved fixes.

| Field | Value |
| :--- | :--- |
| **Part** | Evaluate |
| **Guards** | `feedback.apply` |
| **Triggers** | `review feedback`, `pr feedback`, `pull request review`, `analyze review`, `revisa el feedback`, `comentarios de la review`, `reviewer feedback`, `address review`, `/sdlc-pr-feedback` |
| **Source** | [`SKILL.md`](../../skills/sdlc-pr-feedback/SKILL.md) · [`feedback-report.md`](../../skills/sdlc-pr-feedback/references/feedback-report.md) |

## Goals delivered

```text
Goals delivered by sdlc-pr-feedback:
- Split pasted comments, linter summaries, sdlc-pr-review findings, or PR comments into numbered points with files, lines, and core concerns.
- Verify every point ("guilty until proven innocent") against real code, callers, types, living specs, project rules, and the active OpenSpec change.
- Assign an explicit verdict per point: ACCEPT, REJECT (with evidence), PARTIAL / DEVIATE (adapted fix), or DEFER (out of scope -> offer ticket).
- Flag any valid comment that contradicts a confirmed decision or expands scope as "Plan change: needs your decision" (stops even in auto mode).
- Stop read-only until gate feedback.apply is approved, then update OpenSpec first, implement fixes in layer order, run verification gate, commit, and emit resolution report.
```

## Structured output

### Phase 3 — Review Feedback Analysis report (`$SCRATCH/sdlc-pr-feedback-report.md`)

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

### Phase 5 — Review Feedback Resolved report

```markdown
# Review Feedback Resolved: [<ID>] <Title>

> **TL;DR** — DONE: <one sentence summarizing applied/rejected/deferred points>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Summary>](<ID-URL>) |
| **Fix commits** | `<short-sha>` ... |
| **Applied** | <count / point numbers> |
| **Rejected / Deferred** | <count / point numbers + tickets> |
| **OpenSpec Sync** | `openspec validate --strict`: PASS / N/A |
| **Verification Gate** | PASS |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <one concrete action>.
```

## Workflow & gates

1. **Split:** number every feedback item with file/line and concern.
2. **Verify:** check code, living specs, active OpenSpec change, `rules.invariants`, `rules.paired_files`, `i18n.rule`, and `rules.ui`.
3. **Report & stop (`feedback.apply`):** lint and send `# Review Feedback Analysis:` verbatim; wait for approval (auto mode applies non-plan-changing `ACCEPT`/`PARTIAL` and files `DEFER` tickets).
4. **Update, fix & report:** update OpenSpec first -> apply in layer order -> run full verification gate -> commit (`Address review feedback`) -> push/reply in `pr` mode (never push in `direct`) -> emit `# Review Feedback Resolved:`.

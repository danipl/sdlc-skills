# `sdlc-ticket-audit`

Audit an existing ticket, epic, or subtask against real code, OpenSpec state, ADRs, and confirmed decisions before starting implementation.

| Field | Value |
| :--- | :--- |
| **Part** | Define |
| **Guards** | `ticket.update`, `research` (`close_without_work` always stops) |
| **Triggers** | `audit ticket`, `revisa el ticket`, `revisa el adr`, `cross-check adr`, `is this ticket still needed`, `should this be an epic`, `/sdlc-ticket-audit` |
| **Source** | [`SKILL.md`](../../skills/sdlc-ticket-audit/SKILL.md) · [`audit-report.md`](../../skills/sdlc-ticket-audit/references/audit-report.md) |

## Goals delivered

```text
Goals delivered by sdlc-ticket-audit:
- Verify every Scope/DoD item or subtask against actual code, git history, and OpenSpec state with concrete citations.
- Make Decision 1 with evidence: KEEP, UPDATE (exact before -> after edits), or CLOSE (already done, duplicate, replaced, or false assumption).
- Make Decision 2 based on context-window fit: SINGLE TICKET vs EPIC + N SUBTASKS (or KEEP STRUCTURE / SPLIT / MERGE / COLLAPSE for existing epics).
- Run all 10 consistency checks (required sections, subtask links, ADR ticket list, ADR decision coverage, dependencies, contradictions, project rules, OpenSpec alignment, OpenSpec change state, confirmed decisions).
- Stop read-only before applying any edits or closures (closing without work always asks, even in auto mode).
- Snapshot ticket bodies before applying approved updates, links, ADR edits, or closures, then verify via read-back.
```

## Structured output

### Ticket Audit report (`$SCRATCH/sdlc-ticket-audit-report.md`)

```markdown
# Ticket Audit: [<ID>] <Title>

> **TL;DR** — NEEDS YOUR DECISION: <KEEP | UPDATE | CLOSE> and <SINGLE TICKET | EPIC + N SUBTASKS | KEEP STRUCTURE | ...>, because <main reason>. **You need to:** <approve the changes in section 7 | nothing>.

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Title>](<ID-URL>) |
| **Mode** | Single ticket / Epic with N subtasks / Subtask of [<EPIC-ID>](<url>) |
| **State · Stage** | `OPEN` · `<stage>` |
| **ADR** | [<ADR file or article>](<link>) / None |
| **Research** | [`<id>.md`](<brief path>) / Skipped — <reason> |

## 1. What this ticket asks for
<3-5 short plain-English sentences: current problem, who has it, what changes when done.>

## 2. Where the project stands today
<One sentence: "X of Y items already exist in the code.">

| Ticket item | Status | Evidence |
| :--- | :--- | :--- |
| <Scope/DoD item or subtask> | `Done` / `Partly done` / `Not started` / `Conflicts` / `Unclear` | `path/file:42`, commit, [<ID>](url), spec |

**OpenSpec state:**
| Item | Value |
| :--- | :--- |
| Related living specs | `<spec>` (N req.) |
| Active change for this ticket | `<id>-<slug>` (artifacts, validate) / None |
| Archived change for this ticket | `YYYY-MM-DD-<id>-<slug>` / None |
| Spec conflicts | <spec + requirement> / None |

**Related work:** <other tickets or OpenSpec changes, or "None found (searched: <words>)".>

## 3. Decision 1 — Keep, update, or close
**Verdict: <KEEP | UPDATE | CLOSE>**

Why:
- <reason with evidence>

## 4. Decision 2 — One ticket or epic + subtasks
**Verdict: <SINGLE TICKET | EPIC + N SUBTASKS | KEEP STRUCTURE | SPLIT ... | MERGE ... | COLLAPSE TO SINGLE TICKET>**

| Signal | Measured | Limit for one ticket | Result |
| :--- | :--- | :--- | :--- |
| Separate outcomes | 1 | 1 | Fine |
| Files to change | ~8 | ~12 | Fine |
| Files to read first | ~15 | ~20 | Fine |
| Layers | <codes> | one small feature | Fine |
| Spec capabilities | 1 | 1-2 | Fine |
| Open design decisions | 0 | 0 | Fine |
| Order of delivery | at once | at once | Fine |

Why (context window): <2-3 sentences on working memory fit and risk of the alternative.>

## 5. Consistency checks
| # | Check | Result | Evidence |
| :--- | :--- | :--- | :--- |
| 1 | Required sections | `PASS` / `FAIL` / `N/A` | |
| 2 | Subtask links | | |
| 3 | ADR ticket list | | |
| 4 | Decision coverage | | |
| 5 | Dependencies | | |
| 6 | Contradictions | | |
| 7 | Project rules | | |
| 8 | OpenSpec alignment | | |
| 9 | OpenSpec change state | | |
| 10 | Confirmed decisions | | |

## 6. Problems found
**Blockers** (must fix before work starts):
1. <title> — [<ID>](url). What: <found>. Why it matters: <impact>. Fix: <expected state>.

**Warnings** (should fix, not blocking):
1. <title> — [<ID>](url). What: <found>. Why it matters: <risk>. Fix: <change>.

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

## 7. Recommendation and next step
Proposed changes (nothing is changed until you approve):
1. <exact action>

Next step in the OpenSpec workflow: <from table below>

Options:
1. <Apply all changes, then start `sdlc-ticket-kickoff` on <ID>> (Recommended)
2. <alternative>
3. <Change nothing>

**Recommendation:** <option 1> — <one-sentence reason based on the evidence above>.
```

## Workflow & gates

1. Detect mode (Single ticket, Epic, or Subtask), read linked ADRs, run `research-gate.md`.
2. Inspect code, read-only OpenSpec CLI, git log, and duplicates.
3. Score Decision 1 (`CLOSE` > `UPDATE` > `KEEP`), Decision 2 (sizing signals), and all 10 consistency checks.
4. Write, lint (`output_lint.py --kind report`), and send report verbatim, then **stop** before making changes.
5. After approval, snapshot bodies to `$SCRATCH/audit-snapshot-<id>.json`, apply approved edits/closures/restructuring, and verify via `read` & `children`.

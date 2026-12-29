# Ticket Audit — Report Template & Next Steps

Read right before writing the audit report. Write to `$SCRATCH/sdlc-ticket-audit-report.md`, lint with `python3 -I <config>/scripts/output_lint.py --kind report "$SCRATCH/sdlc-ticket-audit-report.md"`, fix every `ERROR`, and send verbatim. Keep required sections in template order; omit optional analysis sections that do not apply instead of writing `N/A`. Keep `TL;DR`, required facts, `## Decisions`, and the final `Next step` or `Recommendation` line; explain "context window" in plain words the first time.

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

<If UPDATE: table `Part of the ticket | Now says | Should say | Why`. If epic: table `Subtask | Verdict | Reason`.>

## 4. Decision 2 — One ticket or epic + subtasks
**Verdict: <SINGLE TICKET | EPIC + N SUBTASKS | KEEP STRUCTURE | SPLIT ... | MERGE ... | COLLAPSE TO SINGLE TICKET>**
<Omit this section when Decision 1 is CLOSE.>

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

<If epic: breakdown table `Code | Layer | Summary | Reads ~ | Changes ~ | Specs touched | Depends on | Tested alone?`.>
OpenSpec changes this will produce: <N> (one per ticket or subtask).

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
<Omit this block when there are no blockers.>

**Warnings** (should fix, not blocking):
1. <title> — [<ID>](url). What: <found>. Why it matters: <risk>. Fix: <change>.
<Omit this block when there are no warnings.>

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

## 7. Recommendation and next step
Proposed changes (nothing is changed until you approve):
1. <exact action>
<or `No changes needed.`>

Next step in the OpenSpec workflow: <from table below>

Options:
1. <Apply all changes, then start `sdlc-ticket-kickoff` on <ID>> (Recommended)
2. <alternative>
3. <Change nothing>

**Recommendation:** <option 1> — <one-sentence reason based on the evidence above>.
```

## Next step table

| Audit result | Next step |
| :--- | :--- |
| Open design questions | `sdlc-grill`, or `/opsx:explore` if idea is open |
| KEEP or UPDATE, no active change | `sdlc-ticket-kickoff <ID>` |
| UPDATE, active change exists | Update ticket, then `/opsx:update <change>` |
| KEEP, active change validates | `sdlc-ticket-kickoff <ID>` (resumes) |
| Active change with all tasks done | `sdlc-ticket-kickoff <ID>` Phase 6 |
| EPIC + SUBTASKS | Restructure first, then `sdlc-ticket-kickoff` on first subtask or `sdlc-epic-delivery` |
| CLOSE | Close ticket (no OpenSpec step) |

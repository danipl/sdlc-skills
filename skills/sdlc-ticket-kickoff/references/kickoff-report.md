# Kickoff Phase 5: Report Template & Approval Stop

Read right before writing the Phase 5 report.
**Mandatory before sending:** write the report to `$SCRATCH/sdlc-ticket-kickoff-report.md`, run both checks, fix every `ERROR`, and **output that exact linted report verbatim as your final reply** (never summarize or drop table syntax; keep `> **TL;DR** — NEEDS YOUR DECISION:`, the `## Decisions` table with a `Made by` column, and `**Recommendation:** <option> — <reason>` with an em-dash):
```bash
python3 -I <config>/scripts/output_lint.py --kind report "$SCRATCH/sdlc-ticket-kickoff-report.md"
python3 -I <config>/scripts/design_check.py report "$SCRATCH/sdlc-ticket-kickoff-report.md"
```
Keep required sections in template order. Omit optional analysis sections that do not apply; do not use `N/A` placeholders. Keep `TL;DR`, required facts, `## Decisions`, and the final `Next step` or `Recommendation` line. For section 1 diagrams, follow [`report-diagrams.md`](report-diagrams.md).

````markdown
# Ticket Analysis: [<ID>] <Ticket Title>

> **TL;DR** — NEEDS YOUR DECISION: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

## Overview
<1-3 lines: problem and target.>

### Ticket & Branch
| Field | Value |
| :--- | :--- |
| Ticket | [<ID>](<ID-URL>) |
| Title | <Summary> |
| State · Stage | `OPEN` · `<stage>` |
| Active Branch | `<branch>` |
| Base Ref | `<BASE>` |
| Tree Status | Clean |
| Research | [`<id>.md`](<brief path>) / Skipped — <reason> |
| Design Review | Required / Optional |

---

## 1. Description
<2-5 paragraphs: context, user value, technical motivation. No lists. Optional diagram per report-diagrams.md.>

---

## 2. Codebase Alignment & Drift
<Phase 3 table + drift reconciliation.>

---

## 3. Functional Implications
Short summary. Full detail: `design.md`.
- **Actors Affected:** <roles and impact>.
- **Contracts:** <one line per API/message/schema and both paired-files sides, or None>.
- **UI / Screens Affected:** <screen names and widths if `{{ui.enabled}}`, else None>.

---

## 4. Design Review
<[`../../sdlc-config/references/design-review.md`](../../sdlc-config/references/design-review.md) section 8 highlights: link, diagrams, 6 summary bullets, interface code blocks (mandatory for critical changes). Set the facts row to Required or Optional. Omit the whole section only when Optional and it does not apply; a Required or missing marker keeps the section required.>

---

## 5. Non-Functional Implications
Short summary, one line each. Full detail: `design.md`.
- **Project invariants:** <one line per touched invariant>.
- **Security & permissions:** <who can do what; data exposure>.
- **Reliability & failure modes:** <invalid input, retries, empty states>.
- **Localization (i18n):** <keys, locales> / N/A.
- **Platforms & compatibility:** <platforms, deploy order, migrations> / N/A.

---

## 6. Implementation Plan (OpenSpec)

| Field | Value |
| :--- | :--- |
| Change | `openspec/changes/<change>/` |
| Files | [proposal.md](...) · [design.md](...) · [tasks.md](...) · specs: `<capability>` |
| Validation | `openspec validate --strict`: PASS / FAIL · Project rules: PASS / FAIL |
| Plan commit | `<short-sha>` (local, not pushed) |

| Layer | Tasks | What changes |
| :--- | :--- | :--- |
| 1. <LAYER> | 1.1–1.n | one line |

---

## 7. Open Questions
<One Decision Brief per question with default in `design.md`. Omit this section when there are no open questions.>

---

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

---

## Awaiting Your Approval

> **Model-switch checkpoint:** Planning is complete (`openspec-propose`) and implementation (`openspec-apply-change`) has not started yet. If you want to switch models before implementation begins, do it now before replying **Proceed**.

1. **Proceed** — approve the plan; agent re-validates and implements automatically.
2. **Refine** — request changes or note edits made to the files; agent updates, re-validates, and re-shows this report.
3. **Clarify** — answer open questions first.
4. **Blast radius** — analyze what else the change can break, add to `design.md`, and re-show this report. <Only when a trigger fires.>

**Recommendation:** <Proceed | Refine | Clarify | Blast radius> — <one-sentence reason>.
````

## STOP (gate `plan.approve`)

- Do NOT edit application code before explicit **Proceed**.
- Feedback loop (Refine / Clarify / Blast radius): follow [`../../sdlc-config/references/design-review.md`](../../sdlc-config/references/design-review.md) section 7, re-lint, and re-show this report.
- **Auto mode:** `plan.approve` never skips in auto mode. When a blast-radius trigger fires, run `design.blast_radius` before emitting this report, then still STOP with the model-switch warning and wait for explicit **Proceed** before entering Phase 5.5 (`implement-and-close.md`).

# `sdlc-ticket-kickoff`

End-to-end single-ticket delivery: resume check, branch creation, drift alignment, validated OpenSpec plan before approval, implementation, verification, and landing (PR or direct squash).

| Field | Value |
| :--- | :--- |
| **Part** | Define, Execute |
| **Guards** | `research`, `decision`, `plan.approve`, `design.blast_radius`, `land` |
| **Triggers** | `analyze`, `let's do`, `work on`, `implement`, `start`, `proceed`, `approve`, `continue`, `resume`, `/sdlc-ticket-kickoff` |
| **Source** | [`SKILL.md`](../../skills/sdlc-ticket-kickoff/SKILL.md) · [`kickoff-report.md`](../../skills/sdlc-ticket-kickoff/references/kickoff-report.md) · [`analyze-and-plan.md`](../../skills/sdlc-ticket-kickoff/references/analyze-and-plan.md) · [`implement-and-close.md`](../../skills/sdlc-ticket-kickoff/references/implement-and-close.md) |

## Goals delivered

```text
Goals delivered by sdlc-ticket-kickoff:
- Detect prior work immediately (Phase 0 resume) and route to planning, approval, implementation, or close-out without duplicating effort.
- Create or switch to the ticket branch from fresh <BASE> and write/validate the OpenSpec change (proposal.md, delta specs, design.md with Design Review, tasks.md) before touching application code.
- Enforce binding ## Decisions rows from the ticket (confirmed_decision stops even in auto mode).
- Emit a linted, design-checked kickoff report and stop at gate plan.approve until explicit Proceed (or safe auto-mode pass).
- Implement tasks from disk (files are the source of truth), run the full verification gate, and offer manual testing or landing.
- Archive the OpenSpec change, lint PR body / landing title, and land via PR or direct squash commit.
```

## Structured output

### Phase 0 — Resume table (when an active change is found)

```markdown
### Phase 0 — Resume

| Change | Branch | Plan commit | Tasks | State | Next step |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `<change>` | `<branch>` | `<short-sha>` | `X/N` | <state> | <next step> |
```

### Phase 5 — Kickoff analysis & approval report (`$SCRATCH/sdlc-ticket-kickoff-report.md`)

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
<Highlights: link, diagrams, 6 summary bullets, interface code blocks (mandatory for critical changes).>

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

1. **Proceed** — approve the plan; agent re-validates and implements automatically.
2. **Refine** — request changes or note edits made to the files; agent updates, re-validates, and re-shows this report.
3. **Clarify** — answer open questions first.
4. **Blast radius** — analyze what else the change can break, add to `design.md`, and re-show this report. <Only when a trigger fires.>

**Recommendation:** <Proceed | Refine | Clarify | Blast radius> — <one-sentence reason>.
````

### OpenSpec change artifacts committed before approval

```text
openspec/changes/<change>/
  proposal.md    # scope, motivation, ticket link
  specs/         # delta specs (omitted when skip_specs: true)
  design.md      # technical design + ## Design Review
  tasks.md       # ordered layer checklist (- [ ] items)
```

## Workflow & gates

- **Phase 0:** check active OpenSpec change + matching branch -> route to Phases 1–4, Phase 5, Phase 5.5, or Phase 6.
- **Phases 1–4:** fetch ticket + research gate -> branch -> align & drift -> grill open decisions (`decision`) -> write & validate OpenSpec change -> commit plan locally.
- **Phase 5 (`plan.approve`):** lint with `output_lint.py --kind report` and `design_check.py report`; stop until explicit **Proceed** (or safe auto-mode pass after `design.blast_radius`).
- **Phases 5.5–6 (`land`):** implement, verify, offer manual test, archive OpenSpec change, lint PR body/landing title, and land.

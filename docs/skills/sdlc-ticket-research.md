# `sdlc-ticket-research`

Read-only research of a ticket before work starts, producing a reusable Context Brief for `sdlc-ticket-kickoff`, `sdlc-ticket-audit`, and `sdlc-epic-delivery`.

| Field | Value |
| :--- | :--- |
| **Part** | Define |
| **Guards** | `research` |
| **Triggers** | `research ticket`, `context of ticket`, `i don't know this ticket`, `what is this ticket about`, `investiga el ticket`, `contexto del ticket`, `/sdlc-ticket-research` |
| **Source** | [`SKILL.md`](../../skills/sdlc-ticket-research/SKILL.md) · [`context-brief-template.md`](../../skills/sdlc-ticket-research/references/context-brief-template.md) |

## Goals delivered

```text
Goals delivered by sdlc-ticket-research:
- Gather the ticket, comments, parent/children, linked tickets, PRs, ADRs, git history, and OpenSpec state into one verified Context Brief.
- Explain in plain English what the ticket asks and how the relevant code works today, citing file:line, commits, PRs, tickets, ADRs, or specs.
- Document functional impact (actors, before -> after behavior, contracts, data, UI) and non-functional impact (security, perf, reliability, compatibility, observability, i18n, invariants).
- Build a plain-path Impact map (without :line in File column) so research-gate.md can diff it later.
- Separate open questions into "Ask the author", "Check in the code", and "Assumptions".
- Write a single reusable Context Brief at <research.dir>/<id>.md (default .agents/research/<id>.md) without modifying code, branches, specs, or tickets.
```

## Structured output

### Context Brief (`{{research.dir}}/<id>.md`)

```markdown
# Ticket Research: [<ID>] <Title>

> **TL;DR** — DONE: <one sentence: what the ticket really asks and the biggest thing to know>. **You need to:** <answer the questions for the author | nothing>.

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Title>](<ID-URL>) |
| **Author · Created** | <author> · <YYYY-MM-DD> |
| **Description hash** | `<first 12 chars of sha256 of body>` (`printf '%s' "<body>" \| shasum -a 256 \| cut -c1-12`) |
| **State · Stage** | `OPEN` · `<stage>` |
| **Researched on** | <YYYY-MM-DD> |
| **Base commit** | `<short-sha>` of `<BASE>` |
| **Size (about)** | <n> files to change · <n> to read · layers <codes> · specs <n> |

## 1. What the ticket asks, in plain words
<3-5 short sentences: current problem, who has it, what changes when done.>

## 2. Background and history
<Chronological story with evidence.>
| Item | Link | What it tells us |
| :--- | :--- | :--- |

## 3. How the code works today
<Main flow step by step with `file:line`, plus why via commit/ticket. Optional diagram per report-diagrams.md.>

## 4. Functional impact
- **Actors:** ...
- **Behavior:** before -> after, one line each.
- **Contracts:** ... / None.
- **Data:** ... / None.
- **UI:** ... / N/A.

## 5. Non-functional impact
| Area | Impact |
| :--- | :--- |
| Security and permissions | |
| Performance | |
| Reliability | |
| Compatibility | |
| Observability | |
| Localization | |
| Project invariants | |

## 6. Impact map
| Area | File | Lines | Why it is affected | Who depends on it |
| :--- | :--- | :--- | :--- | :--- |

## 7. Risks
1. <risk> — What: <found>. Why it matters: <impact>. Fix: <how to find out or avoid it>.

## 8. Open questions
**Ask the author** (<name>):
1. <question> — why it matters: <one line>.

**Check in the code:**
1. <question>

**Assumptions** (used when nobody answers):
1. <assumption>

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <from Next step selection table>.
```

## Workflow & gates

- **Standalone mode:** writes brief and shows full report (or TL;DR + facts + sections 7–8 + link if long).
- **Embedded mode:** skips Step 0 (caller ran it), reuses ticket data, writes brief, prints only TL;DR + link, returns to caller.
- **Refresh:** if a brief already exists, preserves still-valid sections and refreshes only stale parts.
- **Share (gate `ticket.update`, only when asked):** shows exact comment text (usually section 8) and waits for explicit yes before posting.

# Ticket Research — Context Brief Template & Next Steps

Write to `{{research.dir}}/<id>.md` (default `.agents/research/<id>.md`). Lint with `output_lint.py --kind report` and fix every `ERROR`.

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
<Main flow step by step with `file:line`, plus why via commit/ticket. Optional diagram per [`report-diagrams.md`](../../sdlc-ticket-kickoff/references/report-diagrams.md).>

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

**Next step:** <from table below>.
```

## Next step selection

| Research result | Next step |
| :--- | :--- |
| Called by another skill (embedded) | Return to caller after its research gate |
| Questions only the author can answer | Ask author (offer to post section 8 as comment) |
| Design decisions are open | `sdlc-grill` on the ticket with this brief |
| Ticket looks done, duplicate, wrong, or too big | `sdlc-ticket-audit <ID>` (reuses this brief) |
| Clear enough to build | `sdlc-ticket-kickoff <ID>` (reuses this brief) |

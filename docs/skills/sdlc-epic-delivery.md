# `sdlc-epic-delivery`

Deliver an entire epic end to end as an orchestrator: resume check, parallel read-only Phase 1 investigation in child sessions, upfront clarification of all open subtasks, OpenSpec change proposals mapped to dependency streams and waves, fresh child session per subtask in Phase 4 (parallel across independent streams when isolated worktrees are available), and a single publish step (`single_pr`, `stacked_prs`, or `direct`).

| Field | Value |
| :--- | :--- |
| **Part** | Define, Execute |
| **Guards** | `research`, `decision`, `plan.approve`, `land` |
| **Triggers** | `deliver epic`, `implement the epic`, `whole epic`, `remaining tickets of`, `haz la épica`, `épica completa`, `/sdlc-epic-delivery` |
| **Source** | [`SKILL.md`](../../skills/sdlc-epic-delivery/SKILL.md) · [`waves-and-reports.md`](../../skills/sdlc-epic-delivery/references/waves-and-reports.md) |

## Goals delivered

```text
Goals delivered by sdlc-epic-delivery:
- Resume across an entire epic (Done / In review / Built locally / Applying / Proposed / Open) without redoing completed subtasks.
- Delegate Phase 1 per-subtask investigation (read-only, parallel) to child sessions when supported, then synthesize findings and clarify upfront in Phase 2.
- Write and validate an OpenSpec change for every open subtask, mapped to independent dependency streams and nominal waves.
- Delegate every Phase 4 subtask implementation to a fresh child session: parallel across streams with isolated worktrees, serialized without worktrees, or single-session fallback when child sessions are unavailable.
- Build and verify every stream locally; on failure (3 fix rounds) or unforeseen critical decision, stop launching new subtasks, drain in-flight sessions to local commits, and hold all publishing.
- Act as the single publisher: integrate branches, archive every OpenSpec change, lint PR bodies and landing titles, and publish once (single_pr, stacked_prs, or direct).
```

## Structured output

### Phase 3 — Epic Proposal report (`$SCRATCH/sdlc-epic-delivery-proposal.md`)

```markdown
# Epic Proposal: [<EPIC-ID>] <Epic title>

> **TL;DR** — NEEDS YOUR DECISION: <n> OpenSpec changes written and validated. **You need to:** accept the proposal or suggest changes.

| Subtask | OpenSpec change | What it does (one line) | Stream / Wave | Base branch | Validation | Design Review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| <ID> | [`<change>`](openspec/changes/<change>/proposal.md) | ... | A / Wave 1 | `main` / `<parent>` | passed | [design.md](openspec/changes/<change>/design.md#design-review): ... / N/A |

| Stream / Wave | Subtasks | Run | Why |
| :--- | :--- | :--- | :--- |
| Stream A / Wave 1 | <ID-a> -> <ID-b> | Child (parallel) / Child (serial) / Here | ... |

**How this epic lands:** <`direct` (single push) | `pr` (`single_pr`, ready for review / draft) | `pr` (`stacked_prs`, ready for review / draft)>.

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

1. **Accept** — implementation builds and verifies every stream/wave locally, then publishes once. (Recommended)
2. **Suggest changes** — update affected changes and show this proposal again.
3. **Blast radius** — for <subtasks with trigger>: analyze impact, add to `design.md`, show again. <Only if trigger fires.>

**Recommendation:** Accept — <reason>.
```

### Phase 5 — Epic Delivered report (`$SCRATCH/sdlc-epic-delivery-report.md`)

```markdown
# Epic delivered: [<EPIC-ID>] <Epic title>

> **TL;DR** — <DONE | BLOCKED | FAILED>: <n> subtasks <published as PRs | landed on default_branch | held locally after failure>. **You need to:** <one action, or "nothing">.

## Subtasks

| Subtask | Published as | Base | Ran | Gate | Ticket |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [<ID>](<url>) — <title> | PR [#<pr>](<url>) / `<sha>` / Local | `main` / `<parent>` | Child (parallel) / Child (serial) / Here | PASS / FAIL | In review / Closed / In progress |
| [<EPIC-ID>](<url>) (epic) | PR [#<pr>](<url>) / — | `main` / — | — | — | In review / Closed / In progress |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

## Not done or not verified
- <e.g. PRs open for human review (not auto-merged); manual test not run; held subtasks for Phase 0 resume>

## Follow-ups
- In `pr` mode: review and merge PRs in stack order (`main <- A <- B <- C` for `stacked_prs`).
- In `direct` mode: cut a release with `sdlc-release` when ready; local branches `<list>` can be deleted.

**Next step:** <one concrete action>.
```

## Workflow & gates

- **Phase 0:** check git log, branches, OpenSpec changes, and PRs for epic + every subtask.
- **Phases 1–2 (`research`, `decision`):** fetch epic/children/subtasks, delegate read-only Phase 1 investigation to parallel child sessions when supported, synthesize drift/deps/streams, and **STOP** if any critical question or unresolved `ready vs draft` (`land: ask`) exists.
- **Phase 3 (`plan.approve`):** write & validate OpenSpec changes, map into streams and nominal waves, emit `# Epic Proposal:`, and **STOP** until **Accept** (or safe auto-mode pass after `design.blast_radius`).
- **Phase 4–5:** dispatch fresh child sessions per subtask across streams (or serialize / fall back to single session) -> drain in-flight sessions and hold publishing on failure or behavioral merge conflict -> archive OpenSpec changes -> publish once (`single_pr` / `stacked_prs` / `direct`) -> emit `# Epic delivered:`.

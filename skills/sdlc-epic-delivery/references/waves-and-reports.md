# Epic Delivery — Waves, Landing & Report Templates

## 1. Phase 3.1–3.2: Write OpenSpec changes & plan waves

1. For each open subtask: create branch (`{{repo.branch_pattern}}`) from fresh `<BASE>`, write OpenSpec change (`proposal.md`, delta specs unless `skip_specs: true`, `design.md` with `## Design Review` per [`../../sdlc-config/references/design-review.md`](../../sdlc-config/references/design-review.md), `tasks.md`). For dependent subtasks, describe code after the earlier subtask and name it in `design.md`.
2. Validate each change: `openspec validate <change> --strict` (ignore expected "no deltas" for `skip_specs: true`), project rules, `output_lint.py --kind artifact`, and `design_check.py design openspec/changes/<change>/design.md`.
3. Commit change on ticket branch (`{{repo.commit_pattern}}`, `Add OpenSpec change`). No application code yet.
4. Group open subtasks into **waves**: subtasks in one wave depend only on earlier waves and touch different files. Run a wave in parallel only when it has 2+ real-work subtasks; otherwise run sequentially here.

## 2. Phase 3.3: Epic Proposal & acceptance

Write `$SCRATCH/sdlc-epic-delivery-proposal.md`, lint with `output_lint.py --kind report` and `design_check.py proposal <report> <design.md...>`, fix every `ERROR`, then send verbatim. In `pr` mode, also ask **Ready for review** (checked and merged per wave) vs **Draft** (Wave 1 opens draft PRs and stops) unless already answered.

```markdown
# Epic Proposal: [<EPIC-ID>] <Epic title>

> **TL;DR** — NEEDS YOUR DECISION: <n> OpenSpec changes written and validated. **You need to:** accept the proposal or suggest changes.

| Subtask | OpenSpec change | What it does (one line) | Wave | Validation | Design Review |
| :--- | :--- | :--- | :--- | :--- | :--- |
| <ID> | [`<change>`](openspec/changes/<change>/proposal.md) | ... | 1 | passed | [design.md](openspec/changes/<change>/design.md#design-review): ... / N/A |

| Wave | Subtasks | Run | Why |
| :--- | :--- | :--- | :--- |
| 1 | <ID-a> | Here / Parallel | ... |

**How each subtask lands:** <`direct` | `pr` ready for review | `pr` draft>.

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

1. **Accept** — implementation starts and runs through the planned waves. (Recommended)
2. **Suggest changes** — update affected changes and show this proposal again.
3. **Blast radius** — for <subtasks with trigger>: analyze impact, add to `design.md`, show again. <Only if trigger fires.>

**Recommendation:** Accept — <reason>.
```

- **Suggest changes:** update via `openspec-update-change`, re-validate, amend change commit, re-show.
- **Blast radius:** run analysis, run `design_check.py design ... --blast-radius done`, amend commit, re-show (never starts implementation).
- **Auto mode:** run triggered blast radius first (`design.blast_radius`); if all validate and no critical decision blocks, print `Auto: plan.approve -> Accept — <reason>`, show report, and continue.
- **Accepted:** set epic stage to `in_progress` and start Phase 4.

## 3. Phase 4: Apply waves & land

Ticket stages: `backlog` -> `in_progress` (at apply start; epic at acceptance) -> `review` (all tasks ticked / PR open) -> `close-done` (landed; epic when last subtask closes). If a tracker update fails, continue, retry at the end, and list any leftover ticket.

For each wave in order:
1. Set subtask stage `in_progress`. `git fetch` and rebase ticket branch onto `<BASE>`. If an earlier wave changed assumptions, update the change and re-validate (interrupt only if behavior, scope, or an invariant changes against accepted proposal).
2. **Parallel waves (when harness supports worktree subagents):** one worker per subtask in its own worktree (keep one here); brief: apply accepted change, run verification gate, commit on ticket branch, do NOT push or land.
3. **Implement & verify:** tick all `tasks.md` items, run verification gate, commit (`{{repo.commit_pattern}}`, split by `{{rules.commit_groups}}`), set stage `review`.
4. **Land (this session only, one subtask at a time):**
   - For a worker branch: check out here, review diff vs `design.md`/DoD, re-run verification gate on top of `<BASE>`.
   - **`direct` (`integration-direct.md`):** archive change, lint squash title (`--kind commit --landing`), squash-commit onto default branch, push, close ticket.
   - **`pr`, ready for review (`integration-pr.md`):** archive change on branch, push, lint PR body (`output_lint.py --kind pr`) and PR title (`--kind commit --landing`), create PR, wait for `pr-checks`, merge (`pr-merge`), verify ticket closed. If merge is blocked by required reviews (`REVIEW_REQUIRED`), stop landing dependent waves, finish independent work, and list waiting PRs in the report.
   - **`pr`, draft (`integration-pr.md`):** archive Wave 1 branches, push, open draft PRs (do not merge or close tickets), stop before Wave 2. If host refuses draft, ask: create ready for review or stop.
   - Resolve landing conflicts, re-run gate, commit. Close epic (`close-done`) when the last subtask closes.

## 4. Phase 5: Epic report

Write `$SCRATCH/sdlc-epic-delivery-report.md`, lint with `output_lint.py --kind report`, and send verbatim.

```markdown
# Epic delivered: [<EPIC-ID>] <Epic title>

> **TL;DR** — DONE: <n> subtasks landed on `{{repo.default_branch}}`. **You need to:** <one action, or "nothing">.

## Subtasks

| Subtask | Landed as | Ran | Gate | Ticket |
| :--- | :--- | :--- | :--- | :--- |
| [<ID>](<url>) — <title> | `<sha>` / PR [#<pr>](<url>) | Here / Parallel | PASS | Closed |
| [<EPIC-ID>](<url>) (epic) | — | — | — | Closed |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

## Not done or not verified
- <e.g. manual test not run for visible changes; PRs waiting for review>

## Follow-ups
- Cut a release with `sdlc-release` when ready.
- Local ticket branches `<list>` can be deleted.

**Next step:** <one concrete action>.
```

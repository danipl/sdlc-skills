# Epic Delivery — Waves, Publishing & Report Templates

## 1. Phase 3.1–3.2: Write OpenSpec changes & plan waves

**Before the first branch:** in `pr` mode with `autonomy.gates.land: ask`, the user must have answered **ready for review or draft**. If not, go back to Phase 2, ask, and end the turn, also in auto mode.

1. **Plan branch topology** from `{{repo.integration}}` and `{{repo.epic_delivery}}` (default `single_pr` when omitted):
   - **`pr` + `single_pr`:** create one epic branch from fresh `<BASE>` (`{{repo.branch_pattern}}` with `<EPIC-ID>`). Commit every open subtask's OpenSpec change on this epic branch in wave order.
   - **`pr` + `stacked_prs`:** build the dependency graph across open subtasks. Whenever a subtask depends on 2 or more earlier subtasks, linearize that connected component into one chain (`<BASE> <- A <- B <- C`). Independent chains branch from `<BASE>` in parallel. Create each subtask branch from its parent branch (or `<BASE>` for chain roots) and commit its OpenSpec change.
   - **`direct`:** create each subtask branch from `<BASE>` (or its parent branch when dependent) and commit its OpenSpec change.
2. **Write each change:** follow `openspec-propose` when installed (else CLI steps in `../../sdlc-config/references/openspec.md`) to write `proposal.md`, delta specs (unless `skip_specs: true`), `design.md` with `## Design Review` per [`../../sdlc-config/references/design-review.md`](../../sdlc-config/references/design-review.md), and `tasks.md`. For dependent subtasks, describe code after the earlier subtask and name it in `design.md`.
3. **Validate each change:** `openspec validate <change> --strict` (ignore expected "no deltas" for `skip_specs: true`), project rules, `output_lint.py --kind artifact`, and `design_check.py design openspec/changes/<change>/design.md`.
4. **Commit changes locally:** `{{repo.commit_pattern}}` (`Add OpenSpec change`). No application code yet.
5. **Group open subtasks into waves:** subtasks in one wave depend only on earlier waves and touch different files. Run a wave in parallel only when it has 2+ real-work subtasks on independent branches; otherwise run sequentially here.

## 2. Phase 3.3: Epic Proposal & acceptance

Write `$SCRATCH/sdlc-epic-delivery-proposal.md`, lint with `output_lint.py --kind report` and `design_check.py proposal <report> <design.md...>`, fix every `ERROR`, then copy **only** that exact linted file verbatim into your reply (never paraphrase it; line 1 is `# Epic Proposal:`, no `Research:`, `Config:`, `### Phase 1`, or `Questions: none` before `#`, and last line keeps the em-dash `**Recommendation:** <option> — <reason>`). In `pr` mode, `ready vs draft` is resolved in Phase 2 (asked in manual mode or on `autonomy.gates.land: ask`; reused from the existing recommendation in auto mode unless unclear) and recorded here. **STOP after sending this proposal** and wait for the user's explicit **Accept** before entering Phase 4 (in both manual and auto mode).

Chat reports omit optional analysis sections that do not apply instead of printing `N/A`; keep `TL;DR`, required facts, `## Decisions`, and the final `Next step` or `Recommendation` line.

```markdown
# Epic Proposal: [<EPIC-ID>] <Epic title>

> **TL;DR** — NEEDS YOUR DECISION: <n> OpenSpec changes written and validated. **You need to:** accept the proposal or suggest changes.

| Subtask | OpenSpec change | What it does (one line) | Wave | Base branch | Validation | Design Review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| <ID> | [`<change>`](openspec/changes/<change>/proposal.md) | ... | 1 | `main` / `<parent>` | passed | [design.md](openspec/changes/<change>/design.md#design-review): ... / N/A |

| Wave | Subtasks | Run | Why |
| :--- | :--- | :--- | :--- |
| 1 | <ID-a> | Here / Parallel | ... |

**How this epic lands:** <`direct` (single push) | `pr` (`single_pr`, ready for review / draft) | `pr` (`stacked_prs`, ready for review / draft)>.

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

> **Model-switch checkpoint:** Planning is complete (`openspec-propose`) and implementation (`openspec-apply-change`) has not started yet. If you want to switch models before implementation begins, do it now before replying **Accept**.

1. **Accept** — implementation builds and verifies every wave locally, then publishes once. (Recommended)
2. **Suggest changes** — update affected changes and show this proposal again.
3. **Blast radius** — for <subtasks with trigger>: analyze impact, add to `design.md`, show again. <Only if trigger fires.>

**Recommendation:** Accept — <reason>.
```

- **Suggest changes:** update via `openspec-update-change`, re-validate, amend change commit, re-show.
- **Blast radius:** run analysis, run `design_check.py design ... --blast-radius done`, amend commit, re-show (never starts implementation).
- **Auto mode:** run triggered blast radius first (`design.blast_radius`), then still STOP at `plan.approve` with the model-switch warning and wait for explicit **Accept** before entering Phase 4.
- **Accepted:** set epic stage to `in_progress` and start Phase 4.

## 3. Phase 4: Build all waves locally, then publish once

Ticket stages: `backlog` -> `in_progress` (epic at acceptance; subtask at apply start) -> `review` (PRs published in `pr` mode; all tasks verified in `direct` mode) -> `close-done` (after push in `direct` mode). If a tracker update fails, continue, retry at the end, and list any leftover ticket.

### Step A — Build and verify all waves locally (no push, no PRs yet)

For each wave in order:
1. Set each subtask in the wave to stage `in_progress`.
   - **`single_pr`:** work on the epic branch (or merge parallel worktree branches locally into the epic branch).
   - **`stacked_prs`:** rebase or branch each subtask onto its planned parent branch (linearized for multi-parent components; `<BASE>` for independent chain roots).
   - **`direct`:** rebase dependent subtask branches onto earlier local work as needed.
   If an earlier wave changed assumptions, update the OpenSpec change and re-validate (interrupt only if behavior, scope, or an invariant changes against the accepted proposal).
2. **Parallel waves (when harness supports worktree subagents):** one worker per independent subtask in its own worktree (keep one here). Brief: apply accepted change, run verification gate, commit on branch, do NOT push or open PRs.
3. **Implement & verify:** follow `openspec-apply-change` when installed (else `openspec.md` CLI fallback), tick all `tasks.md` items, verify each change with `openspec-verify-change` when installed (else `openspec validate --strict`), run the verification gate, and commit (`{{repo.commit_pattern}}`, split by `{{rules.commit_groups}}`). For worker branches, inspect diff vs `design.md`/DoD and re-run the verification gate after integrating locally.
4. **Failure holdback:** if any subtask fails verification after 3 fix rounds or hits an unforeseen critical decision, stop immediately. Do not open any PR and do not push `{{repo.default_branch}}`. Keep all local commits intact for Phase 0 resume and jump to Phase 5 with status `BLOCKED` or `FAILED`.

### Step B — Publish once (only after every wave passes verification)

- **`pr` mode, `single_pr` (`integration-pr.md`, no auto-merge):**
  1. Archive every subtask's OpenSpec change on the epic branch via `openspec-archive-change` when installed (else `openspec archive "<change>" --yes`, `--skip-specs` if `skip_specs: true`), run `openspec validate --specs`, and commit (`{{repo.commit_pattern}}` `Archive OpenSpec changes and sync specs`).
  2. Push the epic branch (`git push -u {{repo.remote}} <epic-branch>`).
  3. Write one PR body following the 6-section layout in `integration-pr.md`: summarize all subtasks, pull Mermaid code-path/state diagrams, interface diffs, invariants touched, key decisions, and blast radius from each subtask's `design.md` and ticket, and include `{{repo.closes_pattern}}` for every subtask and the epic; lint with `output_lint.py --kind pr` and lint landing title with `output_lint.py --kind commit --landing`.
  4. Run `pr-create` (pass `--draft` when Draft was chosen in Phase 2; same flow for ready and draft, never auto-merge). If host refuses `--draft`, stop and ask: create ready for review or stop.
  5. Set every subtask and the epic to stage `review`.
- **`pr` mode, `stacked_prs` (`integration-pr.md`, no auto-merge):**
  1. In parent-before-child order, archive each subtask's OpenSpec change on its branch via `openspec-archive-change` when installed (else `openspec archive "<change>" --yes`, `--skip-specs` if `skip_specs: true`), run `openspec validate --specs`, and commit; rebase child branches onto their archived parent commits and re-run the verification gate on the final stack tips.
  2. Push all subtask branches in parent-before-child order (`git push -u {{repo.remote}} <branch>`).
  3. In parent-before-child order, write each PR body with `{{repo.closes_pattern}}` and its parent PR link when stacked. Lint each body (`output_lint.py --kind pr`) and landing title (`output_lint.py --kind commit --landing`). Run `pr-create` with `<base>` set to the parent branch (default `{{repo.default_branch}}` for roots) and `--draft` if Draft, without auto-merging. If host refuses `--draft`, stop and ask: create ready for review or stop.
  4. Set every subtask and the epic to stage `review`.
- **`direct` mode (`integration-direct.md`, single push at the end):**
  1. In wave order, archive each subtask's OpenSpec change on its branch via `openspec-archive-change` when installed (else `openspec archive "<change>" --yes`, `--skip-specs` if `skip_specs: true`), run `openspec validate --specs`, and commit.
  2. Fetch `<BASE>`, check out `{{repo.default_branch}}` fast-forwarded to `<BASE>`, and for each subtask in wave order: lint squash title (`output_lint.py --kind commit --landing`), `git merge --squash <branch>`, and commit with `{{repo.closes_pattern}}`. Resolve any conflict and re-run the verification gate before committing.
  3. Run the verification gate on `{{repo.default_branch}}` if `<BASE>` moved, then push `{{repo.default_branch}}` once (`git push {{repo.remote}} {{repo.default_branch}}`).
  4. Close all subtasks and the epic (`close-done`).

## 4. Phase 5: Epic report

Write `$SCRATCH/sdlc-epic-delivery-report.md`, lint with `output_lint.py --kind report`, and send verbatim.

```markdown
# Epic delivered: [<EPIC-ID>] <Epic title>

> **TL;DR** — <DONE | BLOCKED | FAILED>: <n> subtasks <published as PRs | landed on default_branch | held locally after failure>. **You need to:** <one action, or "nothing">.

## Subtasks

| Subtask | Published as | Base | Ran | Gate | Ticket |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [<ID>](<url>) — <title> | PR [#<pr>](<url>) / `<sha>` / Local | `main` / `<parent>` | Here / Parallel | PASS / FAIL | In review / Closed / In progress |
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

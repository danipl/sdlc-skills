# Epic Delivery — Orchestrator, Streams, Publishing & Report Templates

## 0. Phase 1: `InvestigationChildBrief` (read-only child session)

When the harness supports spawning child sessions, launch one read-only child session per open subtask in parallel (no git worktrees required). Without child-session support, run these checks directly in the main session.

```markdown
Inputs: subtask ID + body, living specs list, project rules (.agents/sdlc.yaml).
Rules: read-only (no edits, no branches, no commits, no tracker changes).
Output: touched files, prior implementation/drift, explicit/implicit dependencies, invariants touched, open questions.
```

The orchestrator collects every returned brief, resolves cross-subtask file overlaps and shared local test resources (ports, databases), and builds the dependency graph and independent streams.

## 1. Phase 3.1–3.2: Write OpenSpec changes & plan streams / waves

**Before the first branch:** in `pr` mode with `autonomy.gates.land: ask`, the user must have answered **ready for review or draft**. If not, go back to Phase 2, ask, and end the turn, also in auto mode.

1. **Plan branch topology** from `{{repo.integration}}` and `{{repo.epic_delivery}}` (default `single_pr` when omitted):
   - **`pr` + `single_pr`:** create one epic branch from fresh `<BASE>` (`{{repo.branch_pattern}}` with `<EPIC-ID>`). Commit every open subtask's OpenSpec change on this epic branch in dependency order.
   - **`pr` + `stacked_prs`:** build the dependency graph across open subtasks. Whenever a subtask depends on 2 or more earlier subtasks, linearize that connected component into one chain (`<BASE> <- A <- B <- C`). Independent chains branch from `<BASE>` in parallel. Create each subtask branch from its parent branch (or `<BASE>` for chain roots) and commit its OpenSpec change.
   - **`direct`:** create each subtask branch from `<BASE>` (or its parent branch when dependent) and commit its OpenSpec change.
2. **Write each change:** follow `openspec-propose` when installed (else CLI steps in `../../sdlc-config/references/openspec.md`) to write `proposal.md`, delta specs (unless `skip_specs: true`), `design.md` with `## Design Review` per [`../../sdlc-config/references/design-review.md`](../../sdlc-config/references/design-review.md), and `tasks.md`. For dependent subtasks, describe code after the earlier subtask and name it in `design.md`.
3. **Validate each change:** `openspec validate <change> --strict` (ignore expected "no deltas" for `skip_specs: true`), project rules, `output_lint.py --kind artifact`, and `design_check.py design openspec/changes/<change>/design.md`.
4. **Commit changes locally:** `{{repo.commit_pattern}}` (`Add OpenSpec change`). No application code yet.
5. **Group open subtasks into streams and waves:** build the dependency DAG (explicit dependencies, same-file edits, shared local test resources). Partition independent dependency chains into named streams (for example Stream A: `A1 -> A2`, Stream B: `B1`) and assign each subtask a nominal `Wave` level (topological depth) for overview readability. With isolated worktrees, Phase 4 advances each stream as soon as its parent passes verification (no rigid wave barrier). Without worktrees, Phase 4 runs one fresh child session per subtask sequentially (or in this session if child sessions are unavailable).

## 2. Phase 3.3: Epic Proposal & acceptance

Write `$SCRATCH/sdlc-epic-delivery-proposal.md`, lint with `output_lint.py --kind report` and `design_check.py proposal <report> <design.md...>`, fix every `ERROR`, then copy **only** that exact linted file verbatim into your reply (never paraphrase it; line 1 is `# Epic Proposal:`, no `Research:`, `Config:`, `### Phase 1`, or `Questions: none` before `#`, and last line keeps the em-dash `**Recommendation:** <option> — <reason>`). In `pr` mode, `ready vs draft` is resolved in Phase 2 (asked in manual mode or on `autonomy.gates.land: ask`; reused from the existing recommendation in auto mode unless unclear) and recorded here. **STOP after sending this proposal** and wait for the user's explicit **Accept** before entering Phase 4 (in both manual and auto mode).

Chat reports omit optional analysis sections that do not apply instead of printing `N/A`; keep `TL;DR`, required facts, `## Decisions`, and the final `Next step` or `Recommendation` line.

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

> **Model-switch checkpoint:** Planning is complete (`openspec-propose`) and implementation (`openspec-apply-change`) has not started yet. If you want to switch models before implementation begins, do it now before replying **Accept**.

1. **Accept** — implementation builds and verifies every stream/wave locally, then publishes once. (Recommended)
2. **Suggest changes** — update affected changes and show this proposal again.
3. **Blast radius** — for <subtasks with trigger>: analyze impact, add to `design.md`, show again. <Only if trigger fires.>

**Recommendation:** Accept — <reason>.
```

- **Suggest changes:** update via `openspec-update-change`, re-validate, amend change commit, re-show.
- **Blast radius:** run analysis, run `design_check.py design ... --blast-radius done`, amend commit, re-show (never starts implementation).
- **Auto mode:** run triggered blast radius first (`design.blast_radius`), then still STOP at `plan.approve` with the model-switch warning and wait for explicit **Accept** before entering Phase 4.
- **Accepted:** set epic stage to `in_progress` and start Phase 4.

## 3. Phase 4: Build all streams locally, then publish once

Ticket stages: `backlog` -> `in_progress` (epic at acceptance; subtask at dispatch) -> `review` (PRs published in `pr` mode; all tasks verified in `direct` mode) -> `close-done` (after push in `direct` mode). If a tracker update fails, continue, retry at the end, and list any leftover ticket.

### Step A — Build and verify all streams locally (no push, no PRs yet)

Pick the execution mode dynamically from harness capabilities (no `.agents/sdlc.yaml` key needed):

| Harness capability | Execution mode |
| :--- | :--- |
| Child sessions + isolated git worktrees | **Parallel streams (`Child (parallel)`):** dispatch every ready subtask (all parents verified) in its own fresh child session and worktree. As soon as a subtask passes verification and is integrated locally, dispatch its dependent subtasks immediately without waiting for unrelated streams. |
| Child sessions, no isolated worktrees | **Serialized child sessions (`Child (serial)`):** run one fresh child session per subtask sequentially in dependency order so each subtask gets clean context without corrupting the shared working tree. |
| No child-session support | **Single-session fallback (`Here`):** execute subtasks sequentially directly in this session. |

For each ready subtask:
1. Set the subtask to stage `in_progress` and prepare its branch:
   - **`single_pr`:** branch a worktree from the epic branch (or work on the epic branch when serial). Merge each verified child branch back into the epic branch locally.
   - **`stacked_prs`:** rebase or branch each subtask onto its planned parent branch (linearized for multi-parent components; `<BASE>` for independent chain roots).
   - **`direct`:** rebase dependent subtask branches onto earlier local work as needed.
   If an earlier subtask changed assumptions, update the dependent OpenSpec change and re-validate (interrupt only if behavior, scope, or an invariant changes against the accepted proposal).
2. **Dispatch with `ImplementationChildBrief` (when child sessions are supported):**

```markdown
Inputs: subtask ID, accepted openspec/changes/<change>/, target branch/worktree, propagated auto mode (do not re-ask).
Rules: apply accepted change, tick tasks.md, run openspec-verify-change + verification gate (max 3 fix rounds), commit locally; NEVER push, open PRs, merge to default_branch, or close tickets.
Return: commit SHA(s), gate results, or escalation report (3-round failure / unforeseen critical decision).
```

   For single-session fallback (`Here`), apply via `openspec-apply-change` when installed (else `openspec.md` CLI fallback), tick all `tasks.md` items, verify with `openspec-verify-change` when installed (else `openspec validate --strict`), run the verification gate, and commit (`{{repo.commit_pattern}}`, split by `{{rules.commit_groups}}`).
3. **Integrate & re-verify (orchestrator):** inspect each returned diff vs `design.md` and DoD. In `single_pr` mode, merge the child branch locally into the epic branch and re-run the verification gate. If two parallel branches unexpectedly produce a merge conflict:
   - Resolve trivial, non-behavioral conflicts in the orchestrator and re-run the verification gate.
   - If the conflict changes behavior or verification fails after 3 fix rounds, trigger failure holdback below.
4. **Failure holdback (`Running -> Draining -> Held`):** if any subtask fails verification after 3 fix rounds, hits an unforeseen critical decision, or triggers a behavioral/persistent merge conflict:
   - Enter `Draining`: launch **no** new subtasks.
   - Allow all currently in-flight child sessions to finish and commit locally so Phase 0 resume preserves healthy work.
   - Once all in-flight sessions settle, enter `Held`: open no PRs, do not push `{{repo.default_branch}}`, keep all local commits intact, and jump to Phase 5 with status `BLOCKED` or `FAILED`.

### Step B — Publish once (only after every stream passes verification)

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
  1. In dependency order, archive each subtask's OpenSpec change on its branch via `openspec-archive-change` when installed (else `openspec archive "<change>" --yes`, `--skip-specs` if `skip_specs: true`), run `openspec validate --specs`, and commit.
  2. Fetch `<BASE>`, check out `{{repo.default_branch}}` fast-forwarded to `<BASE>`, and for each subtask in dependency order: lint squash title (`output_lint.py --kind commit --landing`), `git merge --squash <branch>`, and commit with `{{repo.closes_pattern}}`. Resolve any conflict and re-run the verification gate before committing.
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

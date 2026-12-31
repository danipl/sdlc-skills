# Kickoff Phases 5.5–6: Implement & Close-out

Read only after **Proceed** (gate `plan.approve`) or Phase 0 resume of an in-progress/completed change.

## Phase 5.5: Re-validate & implement

1. **Ticket stage:** tracker `set-stage in_progress` (skip if already set).
2. **Reload plan from disk:** read `proposal.md`, `design.md`, `tasks.md`, and delta specs. Check `git status --porcelain openspec/changes/<change>/` and `git diff <plan-commit> -- openspec/changes/<change>/`; if the user edited files, treat disk as authoritative and mention edits in one line.
3. **Re-validate (Phase 4.3 loop, max 3 rounds):** `openspec validate --strict`, project rules, `design_check.py design`, and `output_lint.py --kind artifact` on `design.md`.
   - Pass -> go to step 4 immediately.
   - Fail -> fix format/structure issues yourself; if a fix changes scope, behavior, or a confirmed decision (`scope_change` / `confirmed_decision`, critical), stop and ask with a Decision Brief. Commit any plan edits (`OpenSpec plan: validation fixes`).
4. **Implement automatically:** follow `openspec-apply-change` when installed (else `openspec.md` CLI fallback), executing `tasks.md` layer by layer, verifying each task, and ticking `- [x]`. Delegate layers via `{{delegates}}` when supported.
5. **Self-review:** run `openspec-verify-change` when installed (else `openspec validate --strict` and manual reconciliation per `openspec.md`), checking diff against `design.md`, delta specs, ticket DoD, and project rules (`invariants`, `paired_files`, `i18n`, `ui`). Confirm all `tasks.md` items are ticked. In `direct` mode, set ticket stage to `review`.

## Phase 6: Close-out — verify, commit, manual test or land

Follow the active integration reference (`integration-pr.md` or `integration-direct.md` from Step 0 `LOAD:`).

1. **Verification gate (Step 0):** run `format_check`, `lint`, `typecheck`, `test` in order. Fix any failure and re-run until all pass.
2. **Commit on ticket branch:** stage code and updated `openspec/changes/<change>/` **by path**. Use `{{repo.commit_pattern}}` (lint with `output_lint.py --kind commit`). If `{{rules.commit_groups}}` is set, make one commit per changed group.
3. **Offer landing choice (gates `manual_test` and `land`):** do not push or archive before the answer. In auto mode, pick the recommended option (`Auto: land -> <option> — <reason>`), still stopping for developer checks if manual test is recommended.

```markdown
### Implementation Complete

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Summary>](<ID-URL>) |
| **Branch** | `<branch>` (local) |
| **Commits** | `<short-sha>` — `<subject>` |
| **OpenSpec Tasks** | `<N>/<N>` tasks complete (`tasks.md`) |
| **Verification Gate** | <each command: PASS> |
| **Manual Test** | Not run / `<passed>/<total>` checks passed (`<report path>`) |

<numbered options from integration-pr.md or integration-direct.md>

**Recommendation:** <option> — <one-sentence reason>.
```

   - If user picks **Manual test**: run [`sdlc-manual-test`](../../sdlc-manual-test/SKILL.md), commit its report (`openspec/changes/<change>/manual-checks-<id>.md`), then show this choice again.
4. **Land (on user choice or auto `land`):**
   - `direct` (`integration-direct.md`): archive change, lint squash title (`--kind commit --landing`), squash onto `{{repo.default_branch}}`, push, close ticket, emit report.
   - `pr` (`integration-pr.md`): resolve **ready for review or draft** (ask in manual mode or on `autonomy.gates.land: ask`; reuse the existing recommendation in auto mode unless unclear), push branch, lint PR body (`output_lint.py --kind pr`) and PR title (`--kind commit --landing`), create PR, set ticket stage to `review`, emit `PR Published` report.
5. **Stay local:** stop without pushing; note plan, branch, and tasks remain on disk.

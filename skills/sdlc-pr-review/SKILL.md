---
name: "sdlc-pr-review"
description: "Strict review of a ticket branch or pull request ('review PR', 'revisa la PR', 'review branch', 'revisa la rama', '/sdlc-pr-review') and post-approval close-out ('close it', 'merge it', 'cierrala', 'squash a main'). Enforces binding BLOCKER/SUGGESTION rules, static checks, i18n audit, invariants, paired files, OpenSpec reconciliation, CI gate, machine review records for triage, re-review, and landing (PR merge or direct squash)."
user-invocable: true
triggers:
  - "review PR"
  - "revisa la PR"
  - "PR review"
  - "review branch"
  - "revisa la rama"
  - "revisala otra vez"
  - "/sdlc-pr-review"
  - "cierrala"
  - "ciérrala"
  - "cierra la PR"
  - "mergeala"
  - "squash a main"
metadata:
  workflow: "Branch/PR review -> findings -> re-review -> close-out via integration.md"
---

# SDLC PR Review — Strict Review & Close-out

Part: Evaluate · Guards: `review.post`, `land` · [Principles](../sdlc-config/references/principles.md)

## Step 0 (mandatory, before anything else)

Follow [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md):
1. Run `python3 -I <config>/scripts/sdlc_config.py ready --skill sdlc-pr-review`. If `NOT_READY`, stop and hand off to `sdlc-config`.
2. Load only files listed in `LOAD:` lines from `ready`.
3. Follow [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md).

`<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`. `<S>` = this skill's `scripts/` folder.
- `pr` mode: review PR (`code-host.md`), post review (`review.post`), and on "close it" land via `integration-pr.md`.
- `direct` mode: review local/pushed ticket branch, report in chat only (never open/merge PRs), and on "close it" land via `integration-direct.md`.

## 1. Binding severity

- **BLOCKER (request changes):** security/auth/data leaks; violation of `{{rules.invariants}}`; `{{rules.paired_files}}` drift; architecture/layer/spec/ADR/`{{rules.data_model}}` violation; destructive data loss; missing tests for new behavior; scope creep; unhandled errors at trust boundaries; incomplete fix across sibling sites; DoD/tasks not wired; OpenSpec failure (open `- [ ]` tasks, `openspec validate --strict` fail, undeclared contract/interface drift from `design.md`, out-of-scope diff, missing OpenSpec change on behavior change, `design_check.py design` fail); `{{i18n.enabled}}` hardcoded/missing keys; `{{rules.ui}}`/`{{ui.style_rules}}` violation; verification gate or CI failure; `{{review.static_checks}}` blockers or `{{review.blockers}}`.
- **SUGGESTION (non-blocking):** style/maintainability/clarity drift; mixed `{{rules.commit_groups}}` commits; untested non-critical delta-spec scenario (raise to BLOCKER for `{{review.critical_areas}}`, permissions, or data isolation).

## 2. Review workflow

1. **Target & safe checkout:** find PR (`pr-list <ID>` / `pr-view`) or branch (`git branch -a | grep -i <id>`). If not already on the branch, use a detached worktree `git worktree add "$SCRATCH/review-<id>" <branch> --detach` and clean up after (`git worktree remove --force ... && git worktree prune`).
2. **Diff & automated checks:**
   - `git fetch {{repo.remote}} {{repo.default_branch}} && git diff <BASE>...HEAD --stat` + full diff.
   - `python3 -I <S>/pr_review_checks.py <BASE> "$SCRATCH/review-checks-<id>.md"` (verify each `FAIL`/`WARN` in diff).
   - If `{{i18n.enabled}}`: `python3 -I <S>/i18n_audit.py <BASE>` (unresolved key = BLOCKER; check dynamic keys and hardcoded strings).
   - Run full verification gate (Step 0). In `pr` mode, run `pr-checks` (if CI fails only on quota and `{{review.ci_quota_fallback}}` is true, state it and rely on local gate).
3. **Checklist:** verify build/tests, run `openspec-verify-change` when installed (else `openspec validate --strict` per `openspec.md`), reconcile OpenSpec in both directions (plan -> code, code -> plan, `design_check.py design` per [`../sdlc-config/references/design-review.md`](../sdlc-config/references/design-review.md) section 9 — missing `## Design Review` on legacy plan is SUGGESTION), project rules, and ticket DoD.
4. **Report & machine record:** **MUST read** [`references/review-report.md`](references/review-report.md) sections 1–2 before writing the report or posting to the PR.
5. **Re-review ("review again" / "revisala otra vez"):** inspect fix commits (`git log <BASE>..HEAD`, `git show`), confirm each prior BLOCKER is fixed with regression tests, re-run static checks + i18n + verification gate + OpenSpec validation, and report `FIXED` / `STILL OPEN`.
6. **Close-out ("close the session", "close it", "the work is finished", "merge it", "cierrala", "squash a main"; gate `land`):** **MUST read** [`references/review-report.md`](references/review-report.md) section 3 before closing out. Lint landing title with `output_lint.py --kind commit --landing`.

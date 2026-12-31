# Integration — Mode `pr` (Pull Request)

Used when `{{repo.integration}}` is `pr`. `<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`.

Rules:
- User choice ("push", "merge it", "close it") is the approval; do not ask again inside these steps.
  In manual mode, ask **Ready or draft** before creating a PR (in auto mode, reuse the existing recommendation).
- Never force-push. Never push a branch the user did not choose to publish.
- The verification gate (Step 0) must pass on the exact commit before any push.

## Commit titles

| Where | Pattern | Example |
| :--- | :--- | :--- |
| Ticket-branch commits | `{{repo.commit_pattern}}` | `[CD-12] Add short-game toggle` |
| PR title & squash subject (`merge_method: squash`) | `{{repo.squash_title_pattern}}` | `feat(CD-12): Short-game toggle` |
| PR title (`merge` or `rebase`) | `{{repo.pr_title_pattern}}` | `[CD-12] Short-game toggle` |
| PR body closes line | `{{repo.closes_pattern}}` (skip if empty) | `Closes #12` |

`{cc_type}`: bug -> `fix`, new behavior -> `feat`, docs -> `docs`, CI -> `ci`, maintenance -> `chore`,
refactor -> `refactor`. `{bang}`: `!` for breaking change (`break` branch), else empty.

Lint landing titles before `pr-create` and `pr-merge`:
```bash
printf '%s\n' "<landing title>" | python3 -I <config>/scripts/output_lint.py --kind commit --landing
```
Lint ticket-branch commits with `--kind commit` (no `--landing`). When `{{rules.commit_groups}}` is set, make one commit per group on the branch.

## Ready or draft

In manual mode, ask as a 2-option question before creating a PR. Skip the question when the user
explicitly said "draft PR", "as a draft", "ready for review", or "not a draft" in this conversation.
In auto mode, reuse the existing recommendation below and record `Auto: land -> <choice> — <reason>`.
Still stop when `autonomy.gates.land: ask` is set or when no clear recommendation exists
(`no_clear_recommendation`). One answer covers all PRs in the same run.

1. **Ready for review** — open for review now; can be merged after checks and review.
2. **Draft** — marked work in progress; cannot merge until marked ready (`pr-ready`).

Recommend **Draft** if manual test was skipped for a visible change, work is unfinished, or earlier CI failed; otherwise recommend **Ready for review**.

## PR body

Write for a human reviewer (behavior before -> after, not file lists or gate tables; see [`pr-body-example.md`](pr-body-example.md)). Lint with `output_lint.py --kind pr $SCRATCH/pr-body.md` and fix every `ERROR`.

Without `{{repo.pr_template}}`, use these 6 sections in order:
```markdown
## Summary
<What changed and why it matters, 1-2 sentences.>

## Why
<Problem in user terms, 1-2 sentences.>

## How
- Before: <behavior before>
- After: <behavior after>

## Design analysis
<Synthesize from `design.md` and the ticket: human-friendly prose plus Mermaid code-path/state diagram, new/modified interface diffs, invariants touched, key decisions (research/grill/implementation), and blast radius. Use `N/A — <reason>` only for trivial changes.>

## Non-functional impact
- <Performance/token cost, compatibility, security, CI time. Or "None".>

## How to review & test
1. <1-3 places to look first and why.>
- <Checks run outside CI, or "Covered by CI.">

Ticket: [<ID>](<ID-URL>)
```
With `{{repo.pr_template}}`, fill every section and include headings named `Summary`, `Why`, `How`, `Design analysis`, `Non-functional impact`, and `How to review & test`.

## Publish (after user chooses "Push + create PR")

1. Resolve **Ready or draft** (ask in manual mode or on `autonomy.gates.land: ask`; reuse the existing recommendation in auto mode) unless already answered.
2. `git push -u {{repo.remote}} <branch>`.
3. Lint landing title (`--kind commit --landing`) and `$SCRATCH/pr-body.md` (`--kind pr`, include `{{repo.closes_pattern}}`). Run code host `pr-create` (with draft flag if Draft).
   If draft is refused by host: stop (do not create ready on your own) and ask: **create ready for review** or **stop** (stops auto mode too).
4. Set ticket stage to `review` (tracker `set-stage`).
5. Emit `PR Published` report (`Pull Request`, `Ticket`, `Branch`, `OpenSpec Change`, `## Decisions`, `**Next step:**`).

## Land (after approval, when user says "close it" / "merge it")

1. Archive active OpenSpec change on the PR branch via `openspec-archive-change` when installed (else `openspec archive "<change>" --yes` per `openspec.md`, `--skip-specs` if `skip_specs: true`), run `openspec validate --specs`, commit (`{{repo.commit_pattern}}` `Archive OpenSpec change and sync specs`), and push.
2. Run `pr-ready` if draft, lint squash title (`--kind commit --landing`), run `pr-merge` with `{{repo.merge_method}}` (always pass `--subject` on squash) and branch deletion if `{{repo.delete_branch_on_merge}}`. Verify merged via `pr-view`.
3. Close ticket (`close-done`) and verify. Check parent epic auto-close (step 4 below).

## Session close-out ("close the session", "close it", "the work is finished")

Run these steps in order when the user finishes a session from `sdlc-ticket-kickoff` Phase 6 or `sdlc-pr-review`:

1. **Tear down test environment:** if a local test stack started by this checkout is running, stop it via `python3 -I ../sdlc-manual-test/scripts/stack_stop.py` (keep the `foreign_work` critical stop for processes not started by this checkout).
2. **Clean up research folder:** delete the entire `{{research.dir}}` (default `.agents/research/`) folder if it exists.
3. **State-aware publish or land:**
   - **No PR exists yet for the branch:** run **Publish** above (push, create PR with `Closes #<n>` for related tickets, set related tickets to stage `review`; do not close tickets before merge).
   - **Approved PR is already open:** run **Land** above (archive OpenSpec, merge PR, run `close-done` on related tickets and verify each is closed).
4. **Parent epic auto-close (after `close-done`):** check tracker `parent` (and `Part of <EPIC-ID>` in the ticket body). If a parent epic exists, list its `children` and task list; when zero open subtasks remain, run `close-done` on the parent epic too, verify it is closed, and include it in the report.

## Choice shown before landing

1. **Manual test** first (`sdlc-manual-test`)
2. **Push + create PR** (asks ready for review or draft)
3. **Push only**
4. **Stay local**

Recommend Manual test for user-visible changes; recommend Push + create PR for non-visible changes or after manual test passed.

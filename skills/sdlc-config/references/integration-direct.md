# Integration — Mode `direct` (Local Squash to Default Branch)

Used when `{{repo.integration}}` is `direct`. `<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`.

Rules:
- Never push a ticket branch and never open a pull request.
- Only `{{repo.default_branch}}` is pushed, receiving one squash commit per ticket.
- Never force-push. Verification gate (Step 0) must pass on the exact commit before pushing.

## Commit titles

| Where | Pattern | Example |
| :--- | :--- | :--- |
| Ticket-branch commits | `{{repo.commit_pattern}}` | `[CD-12] Add short-game toggle` |
| Squash commit on default branch | `{{repo.squash_title_pattern}}` | `feat(CD-12): Short-game toggle` |
| Squash body closes line | `{{repo.closes_pattern}}` (skip if empty) | `Closes #12` |

`{cc_type}`: bug -> `fix`, new behavior -> `feat`, docs -> `docs`, CI -> `ci`, maintenance -> `chore`,
refactor -> `refactor`. `{bang}`: `!` for breaking change (`break` branch), else empty.

Lint the squash title before committing:
```bash
printf '%s\n' "<squash title>" | python3 -I <config>/scripts/output_lint.py --kind commit --landing
```
Lint ticket-branch commits with `--kind commit` (no `--landing`). When `{{rules.commit_groups}}` is set, make one commit per group on the ticket branch.

## Land (after user chooses "Push to `{{repo.default_branch}}`")

1. Archive active OpenSpec change on the ticket branch via `openspec-archive-change` when installed (else `openspec archive "<change>" --yes` per `openspec.md`, `--skip-specs` if `skip_specs: true`), run `openspec validate --specs`, and commit (`{{repo.commit_pattern}}` `Archive OpenSpec change and sync specs`).
2. Update default branch and squash-commit:
   ```bash
   git fetch {{repo.remote}} {{repo.default_branch}}
   git checkout {{repo.default_branch}}
   git merge --ff-only {{repo.remote}}/{{repo.default_branch}}
   git merge --squash <ticket-branch>
   git commit -m "<squash title>" -m "<closes line>"
   ```
   If squash conflicts, resolve, run verification gate, then commit.
3. Run verification gate on the squash commit if `<BASE>` moved since the branch was last verified.
4. Push `{{repo.default_branch}}`:
   ```bash
   git push {{repo.remote}} {{repo.default_branch}}
   ```
   If rejected because `<BASE>` moved: `git fetch`, `git rebase <BASE>`, re-run verification gate, push again.
   If rejected for any other reason (protected branch, permissions): stop and report `BLOCKED`.
5. Verify ticket closed via tracker `read`; if still open, run `close-done` and verify. Check parent epic auto-close (step 4 below).
6. Emit `Pushed to {{repo.default_branch}}` report (`Commit`, `Ticket`, `OpenSpec Change`, `Local branch`, `## Decisions`, `**Next step:**`).

## Session close-out ("close the session", "close it", "the work is finished")

Run these steps in order when the user finishes a session from `sdlc-ticket-kickoff` Phase 6 or `sdlc-pr-review`:

1. **Tear down test environment:** if a local test stack started by this checkout is running, stop it via `python3 -I ../sdlc-manual-test/scripts/stack_stop.py` (keep the `foreign_work` critical stop for processes not started by this checkout).
2. **Clean up research folder:** delete the entire `{{research.dir}}` (default `.agents/research/`) folder if it exists.
3. **Land:** run **Land** above (archive OpenSpec, squash-commit onto `{{repo.default_branch}}`, push, and run `close-done` on related tickets).
4. **Parent epic auto-close (after `close-done`):** check tracker `parent` (and `Part of <EPIC-ID>` in the ticket body). If a parent epic exists, list its `children` and task list; when zero open subtasks remain, run `close-done` on the parent epic too, verify it is closed, and include it in the report.

## Choice shown before landing

1. **Manual test** first (`sdlc-manual-test`)
2. **Push to `{{repo.default_branch}}`** (archive, squash, push, close ticket)
3. **Stay local**

Recommend Manual test for user-visible changes; recommend Push to default branch for non-visible changes or after manual test passed. In auto mode, follow the `manual_test` and `land` gate rules in `autonomy.md` (final manual-test yes/no questions reuse their recommendations; per-check developer answers remain required).

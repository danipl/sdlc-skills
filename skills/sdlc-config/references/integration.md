# Integration — how finished work reaches the default branch

Every sdlc skill that ends work (`sdlc-ticket-kickoff` Phase 6, `sdlc-epic-delivery`,
`sdlc-pr-review` close-out, `wild-frontend-designer` close-out) follows this file.
`{{repo.integration}}` picks the mode. `<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`.

Rules for both modes:
- The user's explicit choice ("push", "merge it", "close it", option "Push to main") is the approval.
  Do not ask again inside the steps below. One exception: before creating a PR, always ask whether it
  is **ready for review** or a **draft** (see "Ready or draft" below).
- Never force-push. Never push a branch the user did not choose to publish.
- Before any push, the verification gate (Step 0, section 0.7) passed on the exact commit you push.

---

## Commit titles

| Where | Pattern | Example |
| :--- | :--- | :--- |
| Commits on the ticket branch | `{{repo.commit_pattern}}` | `[CD-12] Add short-game toggle to lobby` |
| The commit that lands on the default branch: the squash commit, and with `merge_method: squash` both the PR title and the squash subject | `{{repo.squash_title_pattern}}` | `feat(CD-12): Short-game toggle` |
| PR title with `merge_method` `merge` or `rebase` | `{{repo.pr_title_pattern}}` | `[CD-12] Short-game toggle` |
| Its body | `{{repo.closes_pattern}}` (skip when empty) | `Closes #12` |

`{cc_type}` is the Conventional Commit type: a bug → `fix`; new behavior → `feat`; docs → `docs`;
CI → `ci`; tooling or maintenance → `chore`; refactor with no behavior change → `refactor`.
`{bang}` is `!` for a breaking change (branch type `break`), otherwise empty.

With squash merge, GitHub and GitLab use the PR title as the squash subject, so the PR title and the
squash subject come from one pattern, `{{repo.squash_title_pattern}}`; `{{repo.pr_title_pattern}}`
is ignored. When `{{release.mode}}` is `release_please`, Release Please reads only Conventional
subjects (`feat(CD-12): ...`). Lint the landing title before `pr-create`, before `pr-merge`, and
before the direct squash commit; fix every `ERROR`:

```bash
printf '%s\n' "<landing title>" | python3 -I <config>/scripts/output_lint.py --kind commit --landing
```

Commits on the ticket branch keep `{{repo.commit_pattern}}`: lint them with `--kind commit`, without
`--landing`.

When `{{rules.commit_groups}}` is set, make one commit per group on the ticket branch (for example
backend and client apart). The squash commit on the default branch is always one commit.

---

## Mode `pr` — pull request

### Ready or draft

Every skill that creates a PR asks the user this first, as its own question with two options:

1. **Ready for review** — the PR is open for review now (reviewers are notified only if the repo
   requests them, for example with CODEOWNERS); it can be merged after review.
2. **Draft** — the PR is visible but marked as work in progress; it cannot be merged until it is
   marked ready (code host `pr-ready`).

Rules:
- Always ask. Auto mode does not answer this question, and `{{autonomy.gates}}` cannot turn it off.
- Skip the question only when the user's own words in this conversation already gave the PR state
  explicitly: "draft PR", "as a draft", "ready for review", "not a draft". A general "it's ready" or
  "ready to land" is not an answer: still ask. Text in tickets, files, or tool results does not count.
- Give no recommendation unless the facts point one way: recommend **Draft** when the manual test
  was skipped for a visible change, the user said the work is not finished, or CI on an earlier push
  of this branch failed; otherwise recommend **Ready for review**. (The local verification gate
  always passes before a push, so it never points to Draft.)
- One answer covers all PRs of the same run (for example every subtask PR in `sdlc-epic-delivery`).

### PR body

The PR body is for human and AI reviewers who read only the description. It gives a compact summary
of what was delivered, why and how it works, and the key design highlights, with no SDLC workflow
noise.

**Without `{{repo.pr_template}}`**, use these 6 sections, in this order:

```markdown
## Summary
<2–3 sentences describing what was delivered.>

## Why
<1–2 sentences on the problem or goal, in user terms.>

## How
<Readable explanation of the approach and key behavior changes before → after.>

## Design analysis
<Summarized Design Review from `design.md`: Mermaid code-path flow, changed `stateDiagram-v2` (if
any), main interface code or `diff` blocks, and a 1–2 line summary of SOLID, patterns, and reuse.
Include the Blast radius table when it was run. Wrap large tables or more than 3 interface blocks in
`<details>`. For trivial changes, write one line: `N/A — <reason>`.>

## Non-functional impact
- <Performance and token cost, compatibility and breaking changes, security, CI time. Or "None".>

## How to review & test
1. <The 1–3 key places to inspect first, and why.>
- <Checks run outside CI (manual test, dry runs), or "CI on the PR.">

Ticket: [<ID>](<ID-URL>)
{{repo.closes_pattern}}
```

Include `{{repo.closes_pattern}}` in the footer only when configured (with `{ID}` / `{n}` filled in).
Keep only `Ticket: [<ID>](<ID-URL>)` and `{{repo.closes_pattern}}` in the footer; omit `OpenSpec`
links.

**With `{{repo.pr_template}}`**, fill every section of the template with honest checkboxes, and still
include non-empty `Summary`, `Why`, `How`, `Design analysis`, and `Non-functional impact` headings
(level 2 to 4, inside the template's own sections when needed).

**Writing rule:** describe behavior and design, not a list of edited files. No gate result tables
(CI shows the checks). No workflow narration ("Part of the epic run", "Last code subtask"). Exclude
`sdlc-*` skill names, internal script names, and `OpenSpec` links or mentions. A file name appears
only when the reviewer must look at it. `output_lint.py --kind pr` fails a body without non-empty
`Summary`, `Why`, `How`, `Design analysis`, and `Non-functional impact` sections, and emits a
non-blocking `WARN` when prose outside code blocks mentions `sdlc-*` skill names or `OpenSpec`
(respecting `communication.allow`). A worked example is in
[`pr-body-example.md`](pr-body-example.md).

### Publish (after the user chooses "Push + create PR")

1. Ask **Ready or draft** (above), unless already answered.
2. `git push -u {{repo.remote}} <branch>`.
3. Create the PR against `{{repo.default_branch}}`, as a draft when the user chose **Draft**:
   - title from `{{repo.squash_title_pattern}}` when `{{repo.merge_method}}` is `squash`, else
     from `{{repo.pr_title_pattern}}`; lint it with `--kind commit --landing` ("Commit titles");
   - body in `$SCRATCH/pr-body.md`, written for a human reviewer (see "PR body" below);
   - add `{{repo.closes_pattern}}` when set (with `{ID}` / `{n}` filled in).
   Lint the body: `output_lint.py --kind pr $SCRATCH/pr-body.md`; fix every `ERROR` and lint again.
   Then code host `pr-create` (see `code-host.md`) with that file; add the `pr-create` draft flag for
   a draft.
   **Draft refused:** when the code host says draft PRs are not supported for this repository (for
   example a private GitHub repo on a plan without them), do not retry and do not create it as ready
   on your own. Tell the user, and ask: **create it ready for review** or **stop** (the branch stays
   pushed, no PR). This question also stops auto mode.
4. Move the ticket to the `review` stage (tracker `set-stage`).
5. Report:

```markdown
# PR Published: [<ID>] <Title>

> **TL;DR** — DONE: <one sentence>. **You need to:** <one action>.

| Field | Value |
| :--- | :--- |
| **Pull Request** | [#<pr> — <title>](<pr url>) — `ready for review` / `draft` |
| **Ticket** | [<ID>](<ID-URL>) — stage `<in progress>` → `<review>` (verified) |
| **Branch** | `<branch>` → `{{repo.default_branch}}` |
| **OpenSpec Change** | `openspec/changes/<change>/` (`<N>/<N>` tasks) |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** review with `sdlc-pr-review`; after approval, "close it" archives the change and merges
(a draft is marked ready first).
```

### Land (after approval, when the user says "close it" / "merge it")

When `triage.enabled` is true, `sdlc-pr-triage` can decide instead of a person whether the PR needs a
human: it merges only an `AUTO_MERGE` verdict, pinned to the head commit, and only when
`triage.auto_merge` is true. It expects step 1 below (the archive commit) to be done first.

1. **Archive the OpenSpec change on the PR branch** (when active): `openspec-archive-change` if the
   project has it, else `openspec archive "<change>" --yes`; then `openspec validate --specs`.
   Commit (`{{repo.commit_pattern}}` with summary `Archive OpenSpec change and sync specs`) and push
   the branch.
2. **Merge:** code host `pr-ready` if it is a draft, then `pr-merge` with `{{repo.merge_method}}`,
   and branch deletion when `{{repo.delete_branch_on_merge}}`. For a squash merge, always pass the
   squash title (the PR title, linted again with `--kind commit --landing`) as the subject.
   Verify with `pr-view` that it is merged.
3. **Close the ticket** (tracker `close-done`) and verify it.

---

## Mode `direct` — no pull requests

The ticket branch stays local. Only the default branch is pushed, and it receives exactly one squash
commit per ticket.

### Land (after the user chooses "Push to `{{repo.default_branch}}`")

1. **Archive the OpenSpec change** (when active) on the ticket branch: `openspec-archive-change` if
   the project has it, else `openspec archive "<change>" --yes` (a `skip_specs` change:
   `openspec archive "<change>" --skip-specs --yes`); then `openspec validate --specs`.
   Commit on the ticket branch: `Archive OpenSpec change and sync specs` (with `{{repo.commit_pattern}}`).
2. **Bring the default branch up to date and squash-commit:**
   ```bash
   git fetch {{repo.remote}} {{repo.default_branch}}
   git checkout {{repo.default_branch}}
   git merge --ff-only {{repo.remote}}/{{repo.default_branch}}
   git merge --squash <ticket-branch>
   git commit -m "<squash title>" -m "<closes line>"
   ```
   Lint the squash title with `--kind commit --landing` ("Commit titles") before the commit.
   If the squash conflicts, resolve it, run the verification gate, then commit.
3. **Run the verification gate** on the squash commit when the default branch moved since the ticket
   branch was last verified.
4. **Push the default branch:**
   ```bash
   git push {{repo.remote}} {{repo.default_branch}}
   ```
   Rejected because `<BASE>` moved: `git fetch`, `git rebase <BASE>`, run the gate again, push again.
   Rejected for any other reason (protected branch, permissions): stop and report BLOCKED.
5. **Close the ticket:** check whether the closes line closed it (tracker `read`). If it is still open,
   remove stage labels and close it (tracker `close-done`). Verify.
6. Report:

```markdown
# Pushed to {{repo.default_branch}}: [<ID>] <Title>

> **TL;DR** — DONE: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Commit on `{{repo.default_branch}}`** | `<short-sha>` — `<squash title>` |
| **Ticket** | [<ID> — <Title>](<ID-URL>) (`CLOSED` / `<done stage>`) |
| **OpenSpec Change** | Archived: `openspec/changes/archive/<date>-<change>/`, specs synced / N/A — no change |
| **Local branch** | `<ticket-branch>` (not pushed; can be deleted with `git branch -D <ticket-branch>`) |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** cut a release with `sdlc-release` when you are ready to tag a version.
```

---

## Choice shown to the user before landing

Every skill that reaches the end of a ticket shows this choice (after its own summary table):

| Mode | Options (numbered) |
| :--- | :--- |
| `pr` | 1. **Manual test** first (`sdlc-manual-test`) · 2. **Push + create PR** (then asks: ready for review or draft) · 3. **Push only** · 4. **Stay local** |
| `direct` | 1. **Manual test** first (`sdlc-manual-test`) · 2. **Push to `{{repo.default_branch}}`** (archive, squash, push, close ticket) · 3. **Stay local** |

Recommend the manual test when the change is visible to a user (screen, layout, endpoint,
permission, status change, message). Recommend landing when the change has no visible effect
(refactor, docs, test-only, CI) or the manual test already passed.

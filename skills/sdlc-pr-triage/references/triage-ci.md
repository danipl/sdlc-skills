# Triage in CI — how to connect any CI system

The sdlc skills do not write CI pipeline files: every team has its own CI system and its own
pipeline rules. This guide explains how to add `sdlc-pr-triage` to any CI system. It has one
generic pattern, the properties every pipeline must have, the values each system must provide, and
the host settings the user changes by hand.

The configuration is the same for local and CI runs: the `triage` section of `.agents/sdlc.yaml`,
read from the PR's **base commit**. The pipeline passes only what changes per run (PR number, folder,
tokens) as arguments and environment variables.

## 1. The generic pattern

Two stages with different credentials. The stage that reads untrusted text (the PR diff) cannot act.
The stage that acts reads nothing as instructions and runs no model.

```text
Stage 1  triage   read-only credentials; runs the agent
  1. Check out the PR head with full history (both the base and the head commit must exist).
  2. repo.host other only: write pr-context.json from the host API (section 5).
  3. Run the agent: "review PR <n>, then triage it, --mode ci, folder <temp folder>".
     The agent runs sdlc-pr-review (writes <folder>/review.json), then sdlc-pr-triage
     (collect, judgment, finalize).
  4. Keep <temp folder> as a job artifact.

Stage 2  act      write credentials; no agent; runs even when stage 1 failed
  1. Check out the BASE commit. Fetch the PR head commit as data only (git fetch <remote> <head sha>).
  2. Get the artifact of stage 1. A missing artifact is fine: verify fails and the plan is HUMAN_REVIEW.
  3. repo.host github or gitlab:
       python3 -I <skills>/sdlc-pr-triage/scripts/triage_gate.py act --pr <n> --in <folder> --mode ci
     repo.host other:
       python3 -I <skills>/sdlc-pr-triage/scripts/triage_gate.py plan --pr <n> --in <folder> --mode ci --context <folder>/pr-context.json
       then run <folder>/actions.json with the host API (section 5).
  4. Keep act.json or actions.json as an artifact, for audit.
```

`<skills>` is the folder where the sdlc skills are installed in the repository, for example
`.claude/skills` or `.agents/skills`. Stage 2 runs the scripts from the base commit, so a PR cannot
change the code that judges it.

## 2. Required properties

A pipeline is correct only when every item holds. Use this list as the review checklist for the
pipeline change.

| # | Property | Why |
| :--- | :--- | :--- |
| P1 | Triage runs only for PRs into the default branch, after the other required checks finished | `ci_green` must see final results; pending checks give `BLOCKED` |
| P2 | A new push cancels or replaces the running triage of the same PR | an old verdict must not act on a new commit |
| P3 | Stage 1 has read-only credentials | it reads untrusted text |
| P4 | Stage 2 runs no agent and only code from the base commit | PR code must never run with write rights |
| P5 | Stage 2 runs even when stage 1 failed or timed out | a crash must give `HUMAN_REVIEW`, not silence |
| P6 | PRs from forks never get write credentials | outside code is untrusted; triage never merges a fork |
| P7 | The folder is a temporary job folder outside the checkout | triage files are never committed |
| P8 | Later steps read the verdict from `triage_gate.py outputs`, never from an exit code | a failed job never looks like a decision |
| P9 | Secrets are passed to stage 2 only; `signal_commands` never get them | the scripts already strip the environment for signal commands |
| P10 | Triage runs again when a human approves (when the host can trigger on it) | a `HUMAN_REVIEW` status turns to `success` after a human approval |
| P11 | The names of the triage jobs themselves are in `triage.ignore_checks` | otherwise the running triage job counts as a pending check. GitHub: the check names; GitLab: the job names of the merge request pipeline |

## 3. Values each CI system must provide

Every CI system names these values differently. Check each name against the system's own
documentation when you write the pipeline: CI systems rename variables between versions.

| Value | GitHub Actions | GitLab CI | Bitbucket Pipelines | Azure Pipelines |
| :--- | :--- | :--- | :--- | :--- |
| PR number | `github.event.pull_request.number` | `CI_MERGE_REQUEST_IID` | `BITBUCKET_PR_ID` | `System.PullRequest.PullRequestId` |
| Head SHA | `github.event.pull_request.head.sha` | `CI_MERGE_REQUEST_SOURCE_BRANCH_SHA` or `CI_COMMIT_SHA` | `BITBUCKET_COMMIT` | `System.PullRequest.SourceCommitId` |
| Base SHA | `github.event.pull_request.base.sha` | `CI_MERGE_REQUEST_DIFF_BASE_SHA` | from the host API | from the host API |
| Temporary folder | `RUNNER_TEMP` | `mktemp -d` | `mktemp -d` | `Agent.TempDirectory` |
| Outputs to later steps | `GITHUB_OUTPUT` | `artifacts:reports:dotenv` | a file in `artifacts` | `##vso[task.setvariable]` |
| Files between stages | upload and download artifact actions | `artifacts` with `needs` | `artifacts` | pipeline artifacts |
| Run only after other checks | `workflow_run`, or `needs` in one workflow | `needs`, or a later `stage` | a later step | `dependsOn` |
| Cancel on new push | `concurrency` with `cancel-in-progress` | interruptible jobs, auto-cancel redundant pipelines | not built in: compare the head SHA in stage 2 | `autoCancel` / batch settings |

The built-in adapters (`github`, `gitlab`) read the facts themselves with `gh` and `glab`. They need
the host CLI installed and logged in with the token of each stage. On GitHub they read the required
checks, or every check when the repository requires none. On GitLab they read each job of the head
pipeline. Checks that cannot be read are `NOT_CHECKED`, never a pass.

## 4. Outputs

```bash
python3 -I <skills>/sdlc-pr-triage/scripts/triage_gate.py outputs --in <folder>
```

It prints `key=value` lines. Send them to the system's output mechanism (table above):

```text
verdict=AUTO_MERGE|HUMAN_REVIEW|BLOCKED
triage_verdict=AUTO_MERGE|HUMAN_REVIEW|BLOCKED
head_sha=<sha>
shadow=true|false
reasons=<count>
categories=security,architecture
verified=true|false
report=<folder>/triage.md
```

`verdict` is `AUTO_MERGE` only when `verify` (or `plan` / `act`) passed for the same head commit;
otherwise an `AUTO_MERGE` result is reported as `HUMAN_REVIEW`. `triage_verdict` is the raw verdict in
`triage.json`, for reports only: never merge on it.

Exit codes of `triage_gate.py`: `0` done (any verdict), `1` verify rejected the result, `2` internal
error. A rejected or failed run still produces a `HUMAN_REVIEW` plan in stage 2.

## 5. Hosts without a built-in adapter (`repo.host: other`)

Bitbucket, Azure Repos, Gitea, Gerrit, and others work with two files:

1. **Stage 1 and stage 2 write `pr-context.json`** from the host API, with the fields in
   [`pr-context.schema.json`](pr-context.schema.json): head and base SHA, author, fork, draft,
   mergeable, labels, unresolved threads, approvals of the head commit, and the required checks with
   their state. Leave out what the host cannot give: a missing fact is `NOT_CHECKED` and sends the PR
   to a human.
2. **Stage 2 runs `actions.json`** ([`actions.schema.json`](actions.schema.json)) in this order:
   post `comment_file` as a PR comment; add and remove labels; request reviewers; set the commit
   status; approve with the triage identity when `approve` is true; merge only when `merge` is not
   null. Stop before the merge when any earlier action failed. Merge only if the PR head is still
   `merge.sha`: use the API's "expected head commit" field when it has one; otherwise read the head
   right before the merge and compare. A host without labels or reviewer requests skips those actions
   and says so in the comment.

## 6. Commit status and merge rules

Stage 2 reports a commit status named `triage.status_name` (default `sdlc/triage`) on the head commit:

| Verdict | Status | Then |
| :--- | :--- | :--- |
| `AUTO_MERGE` | `success` | the triage identity approves (when `triage.approve`), then merges pinned to the head commit; "merge when checks pass" when `triage.merge_when_checks_pass` |
| `HUMAN_REVIEW` | `pending` | a human reviews; after a human approval of the head commit, the next triage run sets `success` and the host's own rules decide the merge |
| `BLOCKED` | `failure` | the author fixes and pushes |
| shadow mode | no status | humans review as before |

Make `sdlc/triage` a required check only after you turn on `triage.auto_merge`. In shadow mode it
reports nothing, so a required check would block every PR.

## 7. Host checklist (the user does these by hand)

`sdlc-config` prints this list and the doctor checks what it can read. Nobody but the user creates
identities, stores secrets, or changes merge rules.

1. Create a triage identity with the least rights that can comment, create and set labels, set a
   commit status, approve, and merge on this repository. Add its account name to
   `triage.identities`. The act stage creates the `triage.labels` labels when they are missing; a
   label or reviewer that fails never stops the merge.
2. Store its token in the CI secret store, available to stage 2 only.
3. In the merge rules of the default branch: require the `sdlc/triage` status (after shadow mode),
   and keep the approval rule as it is. Code owner rules still apply: a path with an owner still needs
   that owner.
4. Turn on the host's "merge when checks pass" option, when it has one.

| Step | GitHub | GitLab | Bitbucket Cloud |
| :--- | :--- | :--- | :--- |
| 1. Identity | a GitHub App installed on the repository | a project access token (bot user) | an access token or a bot account |
| 3. Merge rules | branch protection or a ruleset: required status check | protected branch, "pipelines must succeed", approval rules | branch restrictions and merge checks |
| 4. Merge when checks pass | "Allow auto-merge" in the repository settings | "merge when pipeline succeeds" | auto-merge, when the plan offers it |

## 8. Notes per CI system

**GitHub Actions**
- Trigger stage 1 on `pull_request` (types `opened`, `synchronize`, `ready_for_review`, `labeled`) and
  on `pull_request_review` (P10). Never use `pull_request_target` together with a checkout of the PR
  code: that runs PR code with write rights.
- Give stage 1 `permissions: contents: read, pull-requests: read, checks: read, statuses: read`.
- Stage 2 checks out `github.event.pull_request.base.sha` and uses the triage identity's token in
  `GH_TOKEN`.

**GitLab CI**
- Run in merge request pipelines (`rules: - if: $CI_PIPELINE_SOURCE == "merge_request_event"`).
- Use a job token or a read-only token in stage 1, and the project access token of the triage
  identity in stage 2 (`GITLAB_TOKEN` for `glab`).
- Approvals do not start a pipeline by default; run the triage again from a scheduled pipeline or a
  webhook when you need P10.

**Bitbucket Pipelines, Azure Pipelines, Jenkins, and others**
- Use `repo.host: other`: write `pr-context.json` in both stages and run `actions.json` in stage 2
  (section 5).
- When the system cannot cancel old runs (P2), stage 2 still protects you: `verify` rejects a result
  whose head commit is no longer the PR head.

## 9. Before you trust it

1. Keep `triage.auto_merge: false` for the first weeks (shadow mode). Triage comments "would merge"
   or the points to check; humans review as before.
2. Compare: count PRs triage marked "would merge" where a human still asked for changes. Fix the
   paths, business rules, or signal commands until there are none for 30 PRs in a row.
3. Ask `sdlc-config` to "turn on triage auto merge". It runs the doctor, asks you once, and opens a
   PR for the change; that PR always goes to a human.

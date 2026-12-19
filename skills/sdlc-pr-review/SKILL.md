---
name: "sdlc-pr-review"
description: "Strict review of a ticket branch or a GitHub pull request — e.g. 'review PR', 'review the PR for <ID>', 'revisa la PR', 'review branch', 'revisa la rama', '/sdlc-pr-review' — and the close-out after approval ('close it', 'merge it', 'cierrala', 'mergeala', 'squash to main'). Binding severity rules, static checks from .agents/sdlc.yaml, i18n audit, project invariants and paired files, DoD and OpenSpec plan reconciliation in both directions, CI gate for PRs, structured report with an AI Agent Prompt when findings exist, re-review of fix commits, then landing (PR merge or direct squash) with OpenSpec archive and ticket close."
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
  workflow: "Branch/PR review -> findings + AI Agent Prompt -> re-review -> close-out via integration.md"
---

# SDLC PR Review — strict review with fixed output

Part: Evaluate · Guards: `review.post`, `land` · [Principles](../sdlc-config/references/principles.md)

> **Step 0 (mandatory, before anything else):** follow
> [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md). It starts with the
> configuration gate: `sdlc_config.py ready --skill sdlc-pr-review`. When the result is `NOT_READY`, stop,
> hand off to `sdlc-config`, and resume this request when the config is ready.
>
> **Output standard (mandatory):** every output follows
> [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md):
> the fixed report skeleton (title, TL;DR with a status, facts table, fixed sections, `Next step` or
> `Recommendation` last), plain English, no AI slop, and findings as What / Why it matters / Fix.
> Lint artifacts, report files, and commit messages with `output_lint.py` before writing or sending them.

`<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`. Scratch files go in the session scratchpad
(`$TMPDIR` when there is none), written below as `$SCRATCH`. `<S>` = this skill's `scripts/` folder.

**Integration mode** (`{{repo.integration}}`):
- `pr` — review the pull request (merge request on GitLab), post the review on it, and on "close it"
  archive + merge. PR commands are code-host operations from
  [`code-host.md`](../sdlc-config/references/code-host.md).
- `direct` — there are no pull requests. Review the local or pushed ticket branch and report in the
  chat. Do not open, approve, or merge PRs. Landing (archive + squash to the default branch) is done
  by `sdlc-ticket-kickoff` Phase 6 or by "close it" here, with the `direct` steps of
  [`integration.md`](../sdlc-config/references/integration.md).

---

## 1. Severity (binding)

### BLOCKER — request changes, must fix before landing

- **Security:** authorization gaps, data one user must not see reaching them, injection, secrets,
  error responses that leak internals, sensitive data in logs.
- **Project invariants:** any violation of a rule in `{{rules.invariants}}`.
- **Paired files drift:** one side of a `{{rules.paired_files}}` group changed without the other, or
  the two sides disagree (names, variants, tags, types).
- **Architecture:** circular dependencies, wrong layer, violations of living specs, ADRs, or
  `{{rules.data_model}}`; logic on the wrong side of a trust boundary (for example a rule enforced only
  in the client).
- **Data loss:** destructive migration, unhandled cascade.
- **Tests:** new behavior without tests, or deleted coverage without replacement.
- **Scope creep:** unrelated refactors bundled into the ticket.
- **Error handling:** crashes on untrusted input, swallowed errors on live paths, missing validation
  at trust boundaries.
- **Incomplete fix:** one site fixed, sibling sites left — grep the same value / variant / key repo-wide.
- **DoD / tasks not wired:** a ticket-claimed or `- [x]` feature that never reaches the live path.
- **OpenSpec plan not met:** a task still open (`- [ ]`); the change fails `openspec validate --strict`;
  the code differs from a contract in `design.md` without a plan update; or the diff adds work listed
  as Out of Scope in `proposal.md`.
- **Missing OpenSpec change:** a branch that changes behavior has no OpenSpec change (`N/A` only for
  docs, CI, or tooling-only changes; say why).
- **i18n:** when `{{i18n.enabled}}`, hardcoded user-facing strings, or keys missing from a locale.
- **UI rules:** when the diff changes UI, a violation of `{{rules.ui}}` or `{{ui.style_rules}}`.
- **Build / format / lint / test break:** any command of the verification gate fails.
- **Project checks** with severity BLOCKER in `{{review.static_checks}}`, and every rule in
  `{{review.blockers}}`.

### SUGGESTION — should fix, does not block

- Style drift from the surrounding code; maintainability (duplication, small helpers); clarity
  (naming, smaller functions, comments for non-obvious rules).
- Commits that mix two `{{rules.commit_groups}}` groups.
- A delta-spec `#### Scenario` without a test. Raise to BLOCKER when the scenario is about one of
  `{{review.critical_areas}}`, permissions, or data isolation.

---

## 2. Review workflow

### Step 1: Target and safe checkout

1. **Find the target:**
   - `pr` mode: code host `pr-list <ID>` (match `<ID>` in title or branch), or the PR the user named
     (`pr-view`). No PR → review the branch.
   - `direct` mode: `git branch -a | grep -i <id>`.
2. **Safe checkout (non-destructive):**
   - Already on the target branch: review in place.
   - Otherwise (dirty tree or another branch): use an isolated worktree:
     ```bash
     git worktree add "$SCRATCH/review-<id>" <branch> --detach
     ```
     Clean up after the review: `git worktree remove --force "$SCRATCH/review-<id>" && git worktree prune`.

### Step 2: Diff and static checks

1. **Diff:**
   ```bash
   git fetch {{repo.remote}} {{repo.default_branch}}
   git diff <BASE>...HEAD --stat
   git diff <BASE>...HEAD
   ```
2. **Static checks:** `python3 -I <S>/pr_review_checks.py <BASE> "$SCRATCH/review-checks-<id>.md"`.
   It checks new TODO / FIXME markers, possible secrets, `{{rules.paired_files}}`,
   `{{rules.commit_groups}}`, and every `{{review.static_checks}}` entry. Read each `FAIL` / `WARN` row
   in the diff before you report it: the script finds candidates, you confirm them.
3. **i18n audit** (when `{{i18n.enabled}}`): `python3 -I <S>/i18n_audit.py <BASE>`. Any unresolved key
   is a BLOCKER. Dynamic keys (template strings) cannot be checked: verify each by hand. Also scan the
   changed UI files for hardcoded user-facing strings.
4. **Verification gate** (Step 0, section 0.7). Any failure is a BLOCKER.

### Step 3: CI gate (`pr` mode)

Code host `pr-checks`. A failing required check is a BLOCKER. When CI fails only
for quota or billing reasons and `{{review.ci_quota_fallback}}` is true, say so and rely on the local
verification gate, naming it in the report.

---

## 3. Checklist

### Build & formatting
- [ ] Every command of the verification gate passes.

### Tests
- [ ] New behavior has tests at the right level.
- [ ] Tests cover failure modes and the project invariants the change touches, not only happy paths.

### OpenSpec reconciliation (both directions)

The OpenSpec change is the approved plan for the ticket (written in `sdlc-ticket-kickoff` Phase 4).

- [ ] **Find the change:** `ls -d openspec/changes/*/ | grep -i "<id>-"`. None → apply the
  "Missing OpenSpec change" rule.
- [ ] **Validate it:** `openspec validate "<change>" --strict`. A failure is a BLOCKER.
- [ ] **Read the plan first:** `proposal.md` (In / Out of Scope), `design.md` (contracts and
  decisions), delta `specs/` (requirements and scenarios), and `tasks.md`.
- [ ] **Plan → code:**
  - No open tasks: `grep -n -- '- \[ \]' <change>/tasks.md` returns nothing.
  - Every task marked `- [x]` is implemented and wired to the live path.
  - Contracts, rules, screens, and copy keys match `design.md`.
  - Every `#### Scenario` in the delta specs has a test covering its WHEN/THEN (list any without one).
- [ ] **Code → plan:**
  - Every changed area in the diff maps to a task or design section.
  - Nothing in the diff is listed as Out of Scope in `proposal.md`.
  - Deliberate drift from the ticket text is documented in `design.md`.
- [ ] **Specs match behavior:** delta specs describe the behavior the diff actually adds, changes, or removes.
- [ ] **Design Review matches the code** ([`design-review.md`](../sdlc-config/references/design-review.md) section 9): run `design_check.py design openspec/changes/<change>/design.md`
  (a failure is a BLOCKER; when `design.md` has no `## Design Review` at all, the plan was written before
  this check existed: report a SUGGESTION to add it, not a BLOCKER); every new or changed interface and state machine in the diff is declared,
  with the same signature; no undeclared call between components; no new SOLID violation without a
  decision; no duplicate of a structure the reuse table chose to reuse; every blast radius mitigation
  task is done.

### Project rules
- [ ] Every rule in `{{rules.invariants}}` the diff touches still holds (cite the code).
- [ ] Both sides of each `{{rules.paired_files}}` group changed together and agree.
- [ ] Copy follows `{{i18n.rule}}` (when `{{i18n.enabled}}`).
- [ ] UI follows `{{rules.ui}}` and `{{ui.style_rules}}` (when the diff changes UI).
- [ ] Commits follow `{{rules.commit_groups}}`.

### DoD
- [ ] Every Definition of Done item of the ticket (tracker `read`) is met, with evidence.

---

## 4. Report

### Chat report (every round, both modes)

```markdown
# Branch Review: [<ID>] <Title> — <APPROVED | APPROVED WITH SUGGESTIONS | REQUEST CHANGES> (Round <k>)

> **TL;DR** — <DONE | NEEDS YOUR DECISION | BLOCKED>: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

**Ticket:** [<ID>](<ID-URL>) · **Target:** `<branch>` → `{{repo.default_branch}}` (<PR [#<pr>](<url>) | no PR>) · `<N>` files, +<ins>/-<del>

**Checks:** Static <PASS/FAIL> · Gate <PASS/FAIL> · i18n <PASS/FAIL/N/A> · OpenSpec <PASS/FAIL> ·
Invariants <PASS/FAIL> · CI <PASS/FAIL/N/A>

## Blockers (<N>)
1. **[BLOCKER-1] <Short title>** — `path/file:10-20`
   - **What:** <the observed fact>.
   - **Why it matters:** <who is affected and how>.
   - **Fix:** <the exact change>.

## Suggestions (<N>)
1. **[SUGGESTION-1] <Short title>** — `path/file:30`
   - **What:** … **Why it matters:** … **Fix:** …

_(re-reviews only: previous-round status, one line per finding: FIXED / STILL OPEN)_

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <one step, e.g. "fix BLOCKER-1, commit, then say 'review again'" or "say 'close it' to archive and land">.
```

When findings exist (Blockers > 0 or Suggestions > 0), also write the full review with the
`## AI Agent Prompt` block (review version of
[`ai-agent-prompt.md`](../sdlc-config/references/ai-agent-prompt.md)):
- `direct` mode: to `$SCRATCH/review-<id>.md`, and give its path.
- `pr` mode (gate `review.post`): post it on the PR with code host `pr-review` (request changes for REQUEST CHANGES,
  comment for APPROVED WITH SUGGESTIONS, approve for APPROVED). If the host refuses (you cannot
  approve your own PR), post it with `pr-comment` and say so.

Remote channel (`{{communication.channels}}`): send only the TL;DR line, the counts, and the link.

### Review record (every round, for `sdlc-pr-triage`)

Triage must know by machine which commit this review judged. After each round, write the record and
mark the posted review with it. `<head>` is `git rev-parse HEAD` of the reviewed checkout (the full id):

```json
{"schema": "review/v1", "verdict": "APPROVED", "head_sha": "<head>", "blockers": 0, "suggestions": 1, "round": 2}
```

- Write it to `$SCRATCH/review-<id>.json`. When `sdlc-pr-triage` started this review (embedded mode,
  locally or in CI), write it to the triage folder as `review.json` instead.
- `pr` mode: end the posted review body with the same JSON in a hidden marker, as its last line:
  `<!-- sdlc:review:v1 {"verdict":"APPROVED","head_sha":"<head>","blockers":0,"suggestions":1,"round":2} -->`.
  Post it even for an APPROVED review with no findings (a one-line body plus the marker), so triage
  finds a record for every reviewed head.
- `verdict` is exactly `APPROVED`, `APPROVED WITH SUGGESTIONS`, or `REQUEST CHANGES`. A record is
  valid only for its `head_sha`: a later push needs a new review (an archive-only commit under the
  OpenSpec root is the one exception triage accepts).

---

## 5. Re-review flow

When re-reviewing fix commits ("revisala otra vez", "review again"):

1. Inspect fix commits: `git log --oneline <BASE>..HEAD` and `git show <sha>`.
2. Verify each previous BLOCKER is fixed and has a regression test covering the failure mode.
3. Run the static checks, the i18n audit, and the verification gate again.
4. Check the OpenSpec change again (`openspec validate "<change>" --strict` and `tasks.md`).
5. Print the updated report with the previous-round status (`FIXED` / `STILL OPEN`).

---

## 6. Close-out: archive, land, close ticket

Gate `land`. In auto mode, an APPROVED verdict lands at once (write `Auto: land → <mode> — <reason>`);
APPROVED WITH SUGGESTIONS lands only after the suggestions are fixed or the user accepts them.
Otherwise: only when the verdict is APPROVED (or APPROVED WITH SUGGESTIONS the user accepts) and the user says
"close it", "merge it", "cierrala", "mergeala", "squash to main", or similar. The user's words are the
approval: do not ask again.

Follow the "Land" steps of `{{repo.integration}}` in
[`integration.md`](../sdlc-config/references/integration.md) (archive the OpenSpec change, merge the PR
or squash-commit to the default branch, push, close the ticket), then show that file's report.
Before `pr-merge` or the squash commit, lint the landing title with `output_lint.py --kind commit
--landing` (`integration.md`, "Commit titles"); fix the PR title or the subject on an `ERROR`.

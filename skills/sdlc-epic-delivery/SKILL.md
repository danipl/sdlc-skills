---
name: sdlc-epic-delivery
description: "Use this skill when the user wants a whole epic (GitHub Issues, GitLab Issues, Jira, Linear, YouTrack, or another board) delivered end to end in one run, with few interruptions — e.g. 'deliver epic <ID>', 'implement the whole epic', 'run <ID> in auto mode until all subtasks are done', 'complete the remaining tickets of <ID>', 'haz la épica <ID> entera', '/sdlc-epic-delivery <ID>'. First analyzes every open subtask (what it needs, drift, dependencies) and asks the important questions only if needed; once everything is clear, proposes the OpenSpec change of every subtask with the delivery plan in waves and asks the user to accept it or suggest changes; after acceptance, applies each change with no further stops, runs independent subtasks in parallel, lands subtasks on one epic branch with one epic PR and one triage (or direct squash, per .agents/sdlc.yaml), and moves every ticket stage through to done. Not for a single ticket (sdlc-ticket-kickoff) or for auditing an epic without building it (sdlc-ticket-audit)."
user-invocable: true
triggers:
  - "deliver epic"
  - "implement the epic"
  - "whole epic"
  - "remaining tickets of"
  - "auto-mode"
  - "haz la épica"
  - "épica completa"
  - "/sdlc-epic-delivery"
---

# SDLC Epic Delivery (0 to 1)

Part: Define, Execute · Guards: `research`, `decision`, `plan.approve`, `land` · [Principles](../sdlc-config/references/principles.md)

> **Step 0 (mandatory, before anything else):** follow
> [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md). It starts with the
> configuration gate: `sdlc_config.py ready --skill sdlc-epic-delivery`. When the result is `NOT_READY`, stop,
> hand off to `sdlc-config`, and resume this request when the config is ready.
>
> **Output standard (mandatory):** every output follows
> [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md):
> the fixed report skeleton (title, TL;DR with a status, facts table, fixed sections, `Next step` or
> `Recommendation` last), plain English, no AI slop, and findings as What / Why it matters / Fix.
> Lint artifacts, report files, and commit messages with `output_lint.py` before writing or sending them.

This skill runs a whole epic: every open subtask goes from ticket to landed work on
`{{repo.default_branch}}`. It reuses [`sdlc-ticket-kickoff`](../sdlc-ticket-kickoff/SKILL.md) for each
subtask, with these differences:

1. **Analyze first, then propose, then apply.** The run starts by analyzing every open subtask and
   what it will need (Phase 1). Important questions, if any, are asked before anything is written
   (Phase 2). Once everything is clear, the OpenSpec changes of **all** open subtasks are proposed and
   shown to the user with the delivery plan (Phase 3). The user accepts it or suggests changes. Only
   after the user accepts does the implementation start (Phase 4).
2. **No stops after the acceptance.** The user's acceptance in Phase 3 **is** the "Proceed" for every
   subtask plan, and the landing choice of kickoff Phase 6. In `pr` mode the Phase 3 question also
   asks **ready for review or draft** for the one epic PR, so the run does not stop for it later.
3. **Parallel where possible.** Subtasks that do not depend on each other and do not touch the same
   files run at the same time.
4. **Land each subtask as soon as it is done**, so later subtasks build on it. How it lands follows
   `{{repo.integration}}` and
   [`../sdlc-config/references/integration.md`](../sdlc-config/references/integration.md).
   Never force-push.
5. **One unit of work, one PR, one triage.** In `pr` mode the subtasks land on one **epic branch**,
   and one **epic PR** takes the epic to the default branch, with one `sdlc-pr-triage` run. In
   `direct` mode each subtask lands on the default branch.

`<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`. `<TARGET>` = where subtasks land: the epic branch
in `pr` mode, `<BASE>` in `direct` mode.

**Stop for the user only at:** the Phase 2 questions (only if needed, gate `decision`) and the Phase 3
acceptance (gate `plan.approve`). In auto mode (`../sdlc-config/references/autonomy.md`) both pass with
your recommendation, and the run stops only for critical decisions — collected in Phase 2 into one stop.
In `pr` mode the **ready for review or draft** question is never answered by auto mode: ask it in
Phase 2 together with the other questions (or, if Phase 2 has none, as the only Phase 3 stop), never
in the middle of Phase 4.
After the acceptance, interrupt only for: a critical decision you could not see before (it changes
the accepted proposal), a failing check you cannot fix in 3 rounds, a push or merge rejected for a
reason other than "`<BASE>` moved", an epic PR triage verdict of `HUMAN_REVIEW` (one stop, at the
end), or an action the safety rules say needs explicit permission.
Everything else you decide, and you list the decisions in the final report.

```text
Phase 0 Resume ──> Phase 1 Analyze all subtasks ──> Phase 2 Clarify (questions, only if needed)
                                                          │
                     ┌────────────────────────────────────┘
                     v
   Phase 3 Propose: OpenSpec change per subtask + waves ──> user accepts? ──no──> update, show again
                     │ yes
                     v
   Phase 4 Apply each wave: apply change per subtask ──> land it, close the ticket
                     │
                     v
            Phase 5 Epic report
```

---

## Phase 0: Resume

Run first, every time. A run can stop (app closed, permission prompt lost) and start again.

1. Read the epic and its subtasks (Phase 1, step 1).
2. For each subtask, find where it stands:
   ```bash
   git fetch {{repo.remote}} {{repo.default_branch}}
   git log <BASE> --oneline --grep "<ID>"
   openspec list --json
   git branch --list "*<id>-*" "*<ID>-*"
   ```
   In `pr` mode also find the epic branch and the epic PR:
   `git branch -a --list "*epic/<epic-id>-*"`, `git log <epic branch> --oneline --grep "<ID>"`, and
   code host `pr-list <EPIC-ID>`.

   | What you find | State | Next step |
   | :--- | :--- | :--- |
   | A commit for `<ID>` on `<BASE>` (or a merged PR) | Done | Skip the work; if the ticket is still open, tracker `close-done` |
   | `pr` mode: a squash commit for `<ID>` on the epic branch | On epic branch | Skip the work; it closes when the epic PR merges |
   | `pr` mode: every open subtask is on the epic branch, the epic PR is open | Epic PR open | Phase 4 step 6 (triage and merge); a draft epic PR is waiting for the user |
   | An open **draft** PR from an earlier draft run (older runs: one PR per subtask) | Waiting for the user | Do not merge it or mark it ready. Report it as waiting; do not start a wave that depends on it |
   | Archived change on the branch but not landed | Landing interrupted | Finish Phase 4 step 5 |
   | Local branch with implementation commits, not landed | Applying | The proposal was accepted: continue Phase 4 on that branch (resume the unticked tasks) |
   | Local branch with only the OpenSpec change commit | Proposed | Phase 3: show the proposal again and ask for acceptance, unless the user accepted it earlier in this conversation |
   | Nothing | Open | Phase 1 |

3. Check `git status` and the current branch. A run that stopped mid-command may have left files moved
   or a half-finished commit: look before you continue.

---

## Phase 1: Analyze every open subtask

Do this for **all** open subtasks before writing anything. The goal is to know what each subtask will
need, and to find every question the user must answer, before any proposal is written.

1. **Fetch the epic and its subtasks:** tracker `read` on the epic, tracker `children`, and the epic
   body's Scope / task list (a subtask may not be linked yet). Read each open subtask in full
   (tracker `read`).
   **Research gate** (gate `research`, [`research-gate.md`](../sdlc-config/references/research-gate.md)):
   check every open subtask, then ask **once** for all subtasks with a signal (auto mode runs them).
   Each brief becomes the starting point of that subtask's step 2.
2. **Read the code each subtask touches** (kickoff Phase 3): prior implementation, drift between the
   ticket text and the code (earlier subtasks of the same epic often change the code the later ones
   describe), living specs in `openspec/specs/`, and the project rules it touches.
3. **Build the dependency graph:**
   - A subtask depends on another when its ticket says so ("do this after U1.2"), when it reads code
     the other one writes, or when both edit the same file.
   - Documentation subtasks usually depend on every code subtask of the epic.
4. **List what each subtask needs:** the files and modules it changes (by `{{layers}}`), contract
   changes (both sides of each `{{rules.paired_files}}` group), screens, copy keys, assets, and the
   verification commands.
5. **List the important questions.** A question is important only when the ticket, the code,
   `openspec/config.yaml`, and the specs do not answer it **and** a wrong guess changes behavior,
   scope, business rules, security, or a rule in `{{rules.invariants}}`. Small choices (a helper name,
   a token value, reusing an existing component) you decide yourself and record in `design.md` under
   Decisions.
6. **Check the tools you will need**, so the run does not fail halfway: every command in
   `{{commands.toolchain}}`, plus `openspec --version`.

```markdown
### Phase 1 — Epic Analysis

| Subtask | Title | State · Stage | Progress | Depends on | Needs | Questions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| <ID> | U1.2 ... | OPEN · <stage> | Open / Done / In progress | <ID> or — | `<paths>` | 0 / <k> |
```

---

## Phase 2: Clarify (only if needed)

- **No important questions:** write `Questions: none — writing the proposals` and go to Phase 3 at once.
- **Some important questions:** write one
  [Decision Brief](../sdlc-config/references/decision-brief.md) per question in the chat (how it works
  today, the problem, options with cost, recommendation), then ask them **all in one question call**
  (up to 4 questions per call; more → several calls in a row, no work in between). Wait for the answers.
- If an answer opens a new important question, ask it the same way. Go to Phase 3 only when nothing
  important is left unclear.
- Questions that affect only a later subtask are still asked now. Never stop during Phase 4 for a
  question you could have seen in Phase 1.

---

## Phase 3: Propose and ask for acceptance

### 3.1 Write the OpenSpec change of every open subtask

For each open subtask, following `openspec-propose` (or the CLI steps in
`../sdlc-config/references/openspec.md`) and the kickoff Phase 4 rules:

1. **Branch:** `{{repo.branch_pattern}}` from the fresh `<TARGET>` (`git fetch` first). In `pr` mode,
   first create the epic branch from `<BASE>` (`{{repo.branch_pattern}}` with type `epic`, the epic id
   and slug, for example `epic/<epic-id>-<slug>`), once per epic.
2. **Write the change** (`proposal.md`, delta specs, `design.md`, `tasks.md`) with the Phase 2 answers
   and your own small decisions in `design.md` under Decisions. For a subtask that builds on an
   earlier one, describe the code as it will be after the earlier subtask, and name that subtask in
   `design.md`. Every subtask gets an OpenSpec change, with no exception: a docs-only or tooling
   subtask (`skip_specs: true`) still gets `proposal.md`, `design.md`, and `tasks.md`, only without
   delta specs. `design.md` includes the `## Design Review` of [`design-review.md`](../sdlc-config/references/design-review.md) (or `N/A — reason`).
3. **Validate** with `openspec validate <change> --strict`, the project rules, and the design check
   (`design_check.py design openspec/changes/<change>/design.md`, [`design-review.md`](../sdlc-config/references/design-review.md) section 5). For a `skip_specs`
   change, `--strict` reports "no deltas": that error is expected; check the project rules by hand.
4. **Commit** the change on the ticket branch (`{{repo.commit_pattern}}`, summary
   `Add OpenSpec change`). Do not write application code yet.

Writing the proposals is planning only, so they may be written in parallel (sub-agents, one per
subtask) when there are many subtasks. This session reviews every proposal before showing them.

### 3.2 Plan the waves

Group the open subtasks into waves from the dependency graph:

- A **wave** holds subtasks that depend only on earlier waves and touch different files.
- Waves run in order. Subtasks inside a wave may run in parallel.
- **Every subtask runs in a fresh worker** (a sub-agent or separate session with its own context)
  when the harness offers workers, also when subtasks run one after another. Reason: a worker pays
  its starting context once, while one long conversation makes every later subtask re-read all
  earlier ones (one measured 5-subtask run grew from about 107 k to 380 k tokens of context).
- Run a wave's workers in parallel when it has two or more subtasks; otherwise one after another.
- Without workers, run the subtasks here, one after another.

### 3.3 Show the proposal and ask

Write the report below, then ask one question: **accept the proposal**, or **suggest changes**. End
with `**Recommendation:** Accept — <reason>` (or name what you would change yourself, if anything).
In `pr` mode, unless the user already answered it (Phase 2 or their own words, see `integration.md`
"Ready or draft"), ask in the same stop a second question: is the epic PR **ready for review**
(triaged, and merged when triage and the gates allow it) or **draft** (it stays open for you after
the last subtask lands on the epic branch).

```markdown
# Epic Proposal: [<EPIC-ID>] <Epic title>

> **TL;DR** — NEEDS YOUR DECISION: <n> OpenSpec changes written and validated. **You need to:** accept the proposal or suggest changes.

| Subtask | OpenSpec change | What it does (one line) | Wave | Validation | Design Review |
| :--- | :--- | :--- | :--- | :--- | :--- |
| <ID> | [`<change>`](openspec/changes/<change>/proposal.md) | ... | 1 | `--strict` passed | [design.md](openspec/changes/<change>/design.md#design-review): <n> interfaces, <n> state machines, SOLID <holds or n justified>, blast radius <Not run or Recommended or Done> / N/A |

| Wave | Subtasks | Run | Why |
| :--- | :--- | :--- | :--- |
| 1 | <ID-a>, <ID-b> | Parallel (2 sessions) | Different files, no dependency |
| 2 | <ID-c> | Here | Docs: needs the final code of wave 1 |

**How each subtask lands:** <`direct`: squash commit on `{{repo.default_branch}}`, pushed | `pr`: squash commit on the epic branch `<epic branch>`, then one epic PR (ready for review or draft), one triage>.

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

1. **Accept** — the implementation starts and runs to the end. (Recommended)
2. **Suggest changes** — I update the changes and show this proposal again. You can name a subtask and a Design Review section, or edit the files.
3. **Blast radius** — for <subtasks with a trigger>: analyze what else each change can break, add it to `design.md`, and show this proposal again. <Only when a trigger fires.>

**Recommendation:** Accept — <reason>.
```

- **The user suggests changes or edits the files:** update the affected changes
  (`openspec-update-change`, and the waves if they move), re-validate (design check included),
  amend the change commit, and show the report again. Repeat until the user accepts.
- **The user chooses Blast radius:** run it for each subtask named ([`design-review.md`](../sdlc-config/references/design-review.md) section 4), run the design check
  with `--blast-radius done`, amend the commit, and show the report again. Blast radius never starts
  the implementation.
- **Check the proposal before sending it:** `output_lint.py --kind report` on the report file, and
  `design_check.py proposal <report file> openspec/changes/<change>/design.md ...` with the change of every subtask (it fails
  when a subtask recommends a blast radius and the proposal has no `**Blast radius**` option).
- **Auto mode:** a blast radius trigger runs the analysis first (gate `design.blast_radius`). When every change validated and no decision is critical, write
  `Auto: plan.approve → Accept — <reason>`, show the report, and continue.
- **The user accepts:** set the epic's stage to `in_progress` and go to Phase 4. Do not ask again
  before any later subtask.

---

## Phase 4: Apply each subtask

Run the waves in order. For each subtask (by a worker, or here without workers), apply its accepted change
with `openspec-apply-change` and the `sdlc-ticket-kickoff` rules, with these settings:

1. **Ticket stage:** move it as it goes (see "Ticket stages" below). `in_progress` when its apply starts.
2. **Rebase the branch:** `git fetch`, then rebase the local ticket branch onto `<TARGET>` (earlier
   waves have just landed). Re-read the code the change touches: if an earlier subtask turned out differently
   from what the proposal assumed, update the change (`openspec-update-change`) and re-validate. Tell
   the user only when this changes behavior, scope, or a project invariant against what they accepted.
3. **Workers:**

   | Harness offers | Do this |
   | :--- | :--- |
   | Separate sessions / worktree subagents | One fresh worker per subtask, each in its **own worktree** (parallel inside a wave, else one after another), brief: "On branch `<ticket-branch>`, apply the accepted OpenSpec change `<change>` with `openspec-apply-change` and the `sdlc-ticket-kickoff` rules; the plan is already approved; implement, run the verification gate (<commands>), commit on the ticket branch; do NOT land it and do NOT push. End with the worker report." |
   | Neither | Run the subtasks here, one after another. |

   The **worker report** is the only thing the worker returns, and the only thing this session keeps
   from it:

   ```text
   Worker report: <ID>
   Branch: <ticket-branch>
   Commits: <short-sha> <subject> (one line each)
   Gate: PASS on tree <tree-sha> | FAIL: <command and last error line>
   Deviations from design.md: <one line each, or None>
   Open points: <one line each, or None>
   ```

   Add the reported tree SHA to this session's `$SCRATCH/gate-passed.txt` (Step 0, section 0.7) only
   when it equals `git rev-parse <ticket-branch>^{tree}`; otherwise run the gate here.
   **Landing is always done by this session**, one subtask at a time, in wave order (step 5).
   Workers never push. This keeps the default branch linear and lets this session re-test each
   landing on top of the previous one.
4. **Implement and verify** (kickoff Phase 5.5 steps 3 to 5): tick every task in `tasks.md`; run the
   verification gate. Commit on the ticket branch (`{{repo.commit_pattern}}`; one commit per
   `{{rules.commit_groups}}` group). Set the ticket stage to `review`.
5. **Land it (this session only), one subtask at a time**, with the steps of `{{repo.integration}}` in
   `integration.md`:
   - **`direct`:** archive the change, squash-commit onto the up-to-date default branch, push, close
     the ticket.
   - **`pr`** (no PR per subtask): archive the change on the ticket branch; run `sdlc-pr-review` on
     the ticket branch (no PR: the review stays in the chat; no human stop; a BLOCKER goes back to the
     worker, up to 3 rounds); run the gate; squash the ticket branch onto the epic branch as one commit
     (`{{repo.squash_title_pattern}}`, the steps of `integration.md` mode `direct` "Land" step 2 with
     the epic branch in place of the default branch); push the epic branch; set the ticket to
     `review`. Never push the ticket branch. No triage per subtask.
   - For a worker's branch: check out its branch here, review the diff against `design.md` and the
     DoD, run the verification gate on top of the current `<BASE>` (skipped when the tree did not
     change, Step 0 section 0.7), then land it.
   - If landing conflicts with what an earlier subtask landed, resolve it, run the gate again, commit.
   - `direct`: after it lands, verify the ticket is closed. When the last open subtask is closed,
     close the epic too (tracker `close-done`).
   - The manual test (`sdlc-manual-test`) is not run in this flow. List the visible changes in the
     epic report so the user can test them later.
6. **Epic PR (`pr` mode, after the last subtask):** follow `integration.md` "Epic PR":
   - Check the epic branch against the latest `<BASE>`: when `<BASE>` moved, merge it into a local
     copy of the epic branch and run the gate there (do not push that merge; the rebase merge of the
     PR replays the subtask commits on the latest `<BASE>`). Only on a conflict, push a merge of
     `<BASE>` into the epic branch (never rebase a pushed branch); the PR then merges with
     `{{repo.merge_method}}`, because a branch with a merge commit cannot be rebase-merged.
   - Write the body with the "PR body" sections for the whole epic, one short part per subtask under
     What changes, one `{{repo.closes_pattern}}` line per subtask and one for the epic. Lint it with
     `output_lint.py --kind pr`. Create the PR, ready or draft as answered in Phase 3.
   - Wait for its checks (code host `pr-checks`), then run `sdlc-pr-triage` once on the epic PR (it
     reuses the subtask reviews only as context; it runs its own review of the epic PR).
     `HUMAN_REVIEW` stops the run once for the user. A draft epic PR is left open for the user.
   - Merge only through gate `triage.merge` or the user's word, with `rebase` when the host allows
     rebase merges (one commit per subtask on the default branch), otherwise `{{repo.merge_method}}`.
     Then close every subtask ticket and the epic (tracker `close-done`) and verify.

---

## Ticket stages

| Stage | When |
| :--- | :--- |
| `backlog` | Before work starts |
| `in_progress` | The proposal is accepted and the subtask's apply starts (the epic: at acceptance) |
| `review` | Every task in `tasks.md` is ticked and final verification starts (in `pr` mode: the subtask landed on the epic branch) |
| `done` (tracker `close-done`) | `direct`: the subtask landed on `{{repo.default_branch}}`. `pr`: the epic PR merged (subtasks and the epic together) |

If a tracker update fails, continue the delivery, retry at the end of the run, and list any ticket
left behind in the report.

---

## Phase 5: Epic report

````markdown
# Epic delivered: [<EPIC-ID>] <Epic title>

> **TL;DR** — DONE: <n> subtasks landed on `{{repo.default_branch}}` (`pr` mode: on the epic branch, epic PR <merged or open>). **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Epic** | [<EPIC-ID>](<url>) — <n> subtasks |
| **Workers** | <n> fresh workers / 0 — the harness offers none |
| **Gate runs** | <n> run, <n> skipped (same tree already passed) |
| **Epic PR** | [#<pr>](<url>) — triage `<verdict>`, <merged or open> / N/A — `direct` mode |

## Subtasks

| Subtask | Landed as | Ran | Gate | Ticket |
| :--- | :--- | :--- | :--- | :--- |
| [<ID>](<url>) — <title> | `<sha>` `<squash title>` (on `<epic branch>` in `pr` mode) | Worker / Here | PASS | Closed / Review |
| [<ID>](<url>) — <title> | already landed before this run | — | — | Closed |
| [<EPIC-ID>](<url>) (epic) | — | — | — | Closed |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each, including the Phase 2 answers and the decisions made without asking> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

<In auto mode, also the "Decided in auto mode" and "Critical decisions asked" tables from autonomy.md.>

## Not done or not verified
- <for example: manual test not run for the visible changes: ...; epic PR waiting for review: ...>

## Follow-ups
- Cut a release with `sdlc-release` when ready to tag a version.
- Local ticket branches `<list>` can be deleted.

**Next step:** manual test of the visible changes with `sdlc-manual-test` (<list of screens or flows>).
````

---

## Rules that always apply

- Every subtask has its own OpenSpec change: written, validated, implemented, archived (specs synced),
  and included in what lands. A subtask without an archived change under `openspec/changes/archive/`
  is not done.
- Application code only on ticket branches; the epic branch and the default branch receive work only
  through the landing steps, run by this session.
- Never force-push. Never push a ticket branch. In `direct` mode never open a PR; in `pr` mode open
  exactly one PR per epic.
- Secrets never go into files, logs, commits, or reports (use placeholders).
- A step you skipped or could not verify is named in the report, never hidden.

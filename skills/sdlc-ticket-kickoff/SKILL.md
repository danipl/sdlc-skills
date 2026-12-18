---
name: sdlc-ticket-kickoff
description: "Use this skill whenever a user wants to start, analyze, implement, approve, or resume a ticket (GitHub Issues, GitLab Issues, Jira, Linear, YouTrack, or another board) — e.g. 'Analyze <ID>', 'Let's do <ID>', 'Work on / Implement / Start <ID>', 'Proceed <ID>', 'Continue <ID>', 'Vamos a hacer <ID>', 'Empezar <ID>', '/sdlc-ticket-kickoff <ID>', or any message with a ticket id that asks for the work. Detects where an earlier session stopped (Phase 0 resume), reads the ticket, prepares a branch from the fresh default branch, checks drift between the ticket, the code and openspec/specs/, writes and validates the OpenSpec change (proposal, specs, design, tasks) BEFORE asking for approval, reports with links to those files, and on approval re-validates, implements automatically, and runs the close-out (manual test offer, OpenSpec archive, then pull request or direct squash to the default branch, as .agents/sdlc.yaml says). Not for hands-on testing of a finished branch (sdlc-manual-test) or a whole epic (sdlc-epic-delivery)."
user-invocable: true
triggers:
  - "analyze"
  - "analiza"
  - "let's do"
  - "vamos a hacer"
  - "work on"
  - "trabajar en"
  - "implement"
  - "implementar"
  - "start"
  - "empezar"
  - "haz el ticket"
  - "proceed"
  - "approve"
  - "aprobado"
  - "continue"
  - "continúa"
  - "resume"
  - "/sdlc-ticket-kickoff"
metadata:
  language_policy: "Analysis, code, and plans in project.artifact_language; conversation in the user's language"
---

# SDLC Ticket Kickoff & Alignment

> **Step 0 (mandatory, before anything else):** follow
> [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md). It starts with the
> configuration gate: `sdlc_config.py ready --skill sdlc-ticket-kickoff`. When the result is `NOT_READY`, stop,
> hand off to `sdlc-config`, and resume this request when the config is ready.
>
> **Output standard (mandatory):** every output follows
> [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md):
> the fixed report skeleton (title, TL;DR with a status, facts table, fixed sections, `Next step` or
> `Recommendation` last), plain English, no AI slop, and findings as What / Why it matters / Fix.
> Lint artifacts, report files, and commit messages with `output_lint.py` before writing or sending them.

Standard workflow for kicking off, analyzing, planning, and implementing one ticket.
`<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`. `<change>` = `{{openspec.change_name}}`
(for example `cd-5-short-game-toggle`). Scratch files go in the session scratchpad (`$TMPDIR` when
there is none), written below as `$SCRATCH`.

**The plan lives in files, not in the chat.** The OpenSpec change (`openspec/changes/<change>/`) is
written and validated before the user is asked to approve. The user reviews those files. Between
approval and implementation the user may switch the model or the harness: the next session finds the
change on disk (Phase 0), validates it again, and starts implementing.

```mermaid
graph TD
    A["Trigger: ticket id"] --> R{"Phase 0: Resume check"}
    R -->|No change yet| B["Phase 1: Fetch the ticket + research gate"]
    B --> C["Phase 2: Branch from the fresh default branch"]
    C --> D["Phase 3: Code & OpenSpec alignment"]
    D -->|Open decisions| D2["Phase 3.5: sdlc-grill on open decisions"]
    D2 --> P
    D -->|No open decisions| P["Phase 4: Write OpenSpec change + validate (fix loop)"]
    P --> E["Phase 5: Kickoff report pointing to the files"]
    E --> F{"STOP: wait for approval (user may switch model/harness)"}
    F -->|Refine / Clarify| P
    R -->|Plan written, user approves| G
    R -->|Plan written, no approval yet| E
    F -->|Proceed| G["Phase 5.5: Re-validate (fix loop), then implement automatically"]
    R -->|Tasks partly done| G
    G --> M{"Optional: guided manual test (sdlc-manual-test)"}
    R -->|All tasks done| H
    M -->|Run| M2["Developer tests each change"]
    M2 --> H
    M -->|Skip| H["Phase 6: Close-out — commit, land (PR or direct), close ticket"]
```

---

## Core principles

1. **Deterministic output first:**
   - Every ticket analysis follows the headers, tables, and order of the report in Phase 5.
   - Never reorder or skip sections. If a subsection does not apply, write `N/A — <one-line reason>`.
2. **No application code before approval:**
   - Before the user says **Proceed**, the only allowed changes are: the Context Brief (Phase 1),
     creating or switching to the ticket branch (Phase 2), writing files inside
     `openspec/changes/<change>/` (Phase 4), and a local commit of those files (no push).
   - Do not edit application code, run mutating builds, or change the ticket before approval.
3. **Spec-anchored planning:** ground all architecture checks in `openspec/config.yaml`,
   `openspec/specs/`, and `{{rules.*}}`.
4. **The files are the source of truth:**
   - After Phase 4, the OpenSpec change files are the plan. The chat report summarizes them and links
     to them; it never contains a different plan.
   - Every later step (approval, validation, implementation, review) reads the files again instead of
     relying on chat memory.
5. **No question without a Decision Brief:** every question to the user — in Phase 3.5, 4.3, 5.5, and
   report section 7 — follows
   [`../sdlc-config/references/decision-brief.md`](../sdlc-config/references/decision-brief.md).

---

## Phase 0: Resume check (always first)

It lets a new session, model, or harness continue where an earlier one stopped.

1. **Find an active change for the ticket:** `openspec list --json`; look for an active (not
   archived) change whose name starts with `<id>-` (ignore case).
2. **If one exists, find its branch and tasks:**
   ```bash
   git branch --list "*<ID>*" "*<id>*"
   openspec instructions apply --change "<change>" --json
   ```
   Switch to the ticket branch if you are not on it (warn first if the working tree is dirty).
3. **Pick the next phase:**

   | What you find | State | Next step |
   | :--- | :--- | :--- |
   | No active change | New ticket | Phase 1 |
   | Change exists, `0/N` tasks done, and the message approves it ("Proceed <ID>", "approve", "go ahead") | Approved, not started | Phase 1 (ticket only) and Phase 2, then Phase 5.5. Skip Phase 3: the analysis is in the files |
   | Change exists, `0/N` tasks done, no approval in the message | Awaiting approval | Read the files and show the Phase 5 report again. Offer to re-run Phase 3 if `<BASE>` moved since the plan commit |
   | Change exists, some tasks done | Implementation in progress | Phase 5.5 (re-validate, then continue with the first open task) |
   | Change exists, all tasks done | Ready for close-out | Phase 6 |

Show this only when a change was found:

```markdown
### Phase 0 — Resume

| Field | Value |
| :--- | :--- |
| Change | `openspec/changes/<change>/` |
| Branch | `<branch>` |
| Plan commit | `<short-sha>` — `<subject>` |
| Tasks | `<done>/<total>` |
| State | Awaiting approval / Approved, not started / In progress / Ready for close-out |
| Next step | Phase <n> — <one line> |
```

---

## Phase 1: Fetch the ticket

Tracker `read` and `comments` for `<ID>` (accept `#<n>` for GitHub / GitLab Issues). If the ticket is an epic, say so
and recommend `sdlc-epic-delivery` (or a kickoff of its first open subtask).

**Research gate** (gate `research`, skipped on a Phase 0 resume): follow
[`research-gate.md`](../sdlc-config/references/research-gate.md). It reuses a fresh Context Brief, runs
`sdlc-ticket-research` in embedded mode when signals show missing context, asks, or skips, in one line.

---

## Phase 2: Branch from the fresh default branch

1. `git fetch {{repo.remote}} {{repo.default_branch}}`.
2. `git status --porcelain` — warn if there are uncommitted changes.
3. **Branch name:** `{{repo.branch_pattern}}` with `{type}` from `{{repo.branch_types}}` (`feature`
   for new behavior, `bugfix` for fixes, `break` for breaking changes) and a short lowercase slug
   (for example `feature/cd-5-short-game-toggle`).
4. **Checkout or create:**
   - Already on the matching branch: confirm.
   - Branch exists: `git checkout <branch>`.
   - New: `git checkout -b <branch> <BASE>`.

```markdown
### Phase 2 — Branch Status

| Field | Value |
| :--- | :--- |
| Active branch | `<branch>` |
| Base | `<BASE>` @ <short SHA, fetched <date>> |
| Action | Created / Switched / Already active / Needs rebase |
| Working tree | Clean / Dirty (<files changed>) |
| Warning | N/A or "Uncommitted changes — confirm before switch" |
```

---

## Phase 3: Code alignment & OpenSpec drift

Never assume the code matches the day the ticket was written. Inspect code and living specs. With a
Context Brief, start from its sections and check only what changed since its `Base commit`:

1. **Extract prompt & acceptance criteria:** Problem, Goal, Scope, Definition of Done, and
   `## AI Agent Prompt`. Read every linked ADR (tracker `read-adr` or `{{adr.path}}`).
2. **Living specs:** `openspec list --specs`; read every spec the ticket touches
   (`openspec show "<spec-id>" --type spec`), plus `{{openspec.key_specs}}` for the areas involved.
3. **Implementation drift:** inspect the code with CodeGraph when `.codegraph/` exists, else grep and
   file reads (use `{{layers}}` paths as a map). Check the project rules the ticket touches:
   - each rule in `{{rules.invariants}}`;
   - both sides of every `{{rules.paired_files}}` group;
   - `{{i18n.rule}}` when `{{i18n.enabled}}`;
   - `{{rules.ui}}` and `{{ui.style_rules}}` when the ticket changes UI.
   Note prior implementations, renamed files, or changed contracts, and write every adjustment in the
   report.
4. **Related skills:** load each `{{rules.related_skills}}` entry whose area the ticket touches.

```markdown
### Phase 3 — Alignment & Drift

| Area | Status | Evidence |
| :--- | :--- | :--- |
| Prior implementation | None / Partial / Done | `file:line` or N/A |
| Drift / divergence | None / Found | old assumption → current reality |
| Ticket prompt usable as-is | Yes / Needs adjustment | one-line reason |
| Specs loaded | `<spec-id>`, ... | paths |
```

---

## Phase 3.5: Grill open decisions (only when needed, gate `decision`)

Run this phase only when Phase 3 leaves decisions that the user must make: drift that changes the
ticket's intent, an ambiguous scope or DoD, or a choice between very different designs. If the ticket
is clear, skip it and write `Grill: skipped — no open decisions` in the report.

1. Load [`sdlc-grill`](../sdlc-grill/SKILL.md) with the ticket and the Phase 3 findings as its
   subject. Skip its Phase 1 steps that Phase 3 already covered.
2. Grill only the open branches, one question at a time, until each is Confirmed, Default, Deferred,
   or N/A. Every question uses a Decision Brief: the chat message with the context comes first, then
   the question. Do not skip the grill and ask with only a question dialog.
3. Feed the Decision Record into Phase 4: confirmed decisions and defaults shape the OpenSpec files,
   and deferred questions go into `design.md` (Open Questions) and report section 7.

---

## Phase 4: Write the OpenSpec change (before approval)

Write the full plan to files now, so the user approves exactly what will be built.

### 4.1 Scaffold

`openspec new change "<change>"` (lowercase). If Phase 0 found the change already, skip this and update
the existing files. If OpenSpec is disabled for this run, write the same four sections into
`$SCRATCH/<id>-plan.md` instead and say so in the report.

### 4.2 Write the four artifacts

For each artifact, in the order the CLI reports as `ready`, get its template and the project rules,
then write it:
```bash
openspec status --change "<change>" --json
openspec instructions <artifact-id> --change "<change>" --json
```

| File | Content (from the Phase 3 analysis and the Decision Record) |
| :--- | :--- |
| `proposal.md` | Why (`<ID>` + ADRs), In Scope / Out of Scope, drift reconciliation, capabilities affected. For `skip_specs: true` tickets: `skip_specs: true` and the reason |
| `specs/<capability>/spec.md` | Delta specs: `ADDED` / `MODIFIED` / `REMOVED Requirements`, RFC 2119 words, `#### Scenario:` WHEN/THEN blocks. None for `skip_specs` |
| `design.md` | Layer by layer in `{{layers}}` order: what changes in each layer, both sides of each `{{rules.paired_files}}` group touched, how each touched invariant stays true; file changes table; the `## Design Review` (code paths, state machines, interfaces with code previews, SOLID and patterns, reuse, blast radius) as [`design-review.md`](../sdlc-config/references/design-review.md) says; decisions, trade-offs, Open Questions |
| `tasks.md` | `- [ ] X.Y` checkboxes grouped by layer in `{{layers}}` order (a task-order rule in `openspec/config.yaml` wins); each task names its verification |

### 4.3 Validation loop (before approval)

1. **CLI validation:** `openspec validate "<change>" --strict --json`.
2. **Project rules check** (the CLI does not check these): every rule under `rules:` in
   `openspec/config.yaml` — for example, the proposal references the ticket and states what is out of
   scope, every requirement has a WHEN/THEN scenario, tasks are small and ordered by layer, and every
   task includes its verification.
3. **Design check:** `python3 -I <config>/scripts/design_check.py design openspec/changes/<change>/design.md`
   (`$SCRATCH/<id>-plan.md` when OpenSpec is disabled; add `--blast-radius done` once the user chose the blast radius), and `output_lint.py --kind
   artifact` on `design.md`. Section 5 of [`design-review.md`](../sdlc-config/references/design-review.md) lists what fails.

If any check fails:
- Fix format and structure problems yourself, then run all three checks again.
- If a fix would change scope, behavior, or a confirmed decision, do not guess: add it to Open
  Questions (`design.md` and report section 7) as a Decision Brief, and leave it for the user.
- Stop after 3 rounds that still fail. Report the remaining errors (`Validation: FAIL`) and recommend
  **Refine**.

### 4.4 Commit the plan locally

Commit only the change folder, so the plan survives a switch of model, harness, or worktree. Do not push.
```bash
git add openspec/changes/<change>/
git commit -m "<{{repo.commit_pattern}} with summary 'OpenSpec plan: <ticket title>'>"
```
After a **Refine**, update the files, run 4.3 again, and add a new commit
(`OpenSpec plan: refine <what changed>`).

---

## Phase 5: Kickoff report & STOP

The report summarizes the files written in Phase 4. Detail lives in the files; link to them instead
of copying them.

````markdown
# Ticket Analysis: [<ID>] <Ticket Title>

> **TL;DR** — NEEDS YOUR DECISION: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

## Overview
<1–3 lines: problem and target.>

### Ticket & Branch
| Field | Value |
| :--- | :--- |
| Ticket | [<ID>](<ID-URL>) |
| Title | <Summary> |
| State · Stage | `OPEN` · `<stage>` |
| Active Branch | `<branch>` |
| Base Ref | `<BASE>` |
| Tree Status | Clean |
| Research | [`<id>.md`](<brief path>) / Skipped — <reason> |

---

## 1. Description
<2–5 paragraphs: context, user value, technical motivation. No lists.>

<Optional diagram — follow "Diagram rules" below. If you skip it, write nothing here.>

---

## 2. Codebase Alignment & Drift
<Phase 3 table, then the reconciliation of any drifted ticket text with the code today.>

---

## 3. Functional Implications
Short summary. Full detail: `design.md`.
- **Actors Affected:** <which of the project roles, and how>.
- **Contracts:** one line per new or changed API / message / schema (name both sides of each paired-files group), or `None`.
- **UI / Screens Affected:** screen names and widths (only when `{{ui.enabled}}`), or `None`.

---

## 4. Design Review
<The fixed summary of [`design-review.md`](../sdlc-config/references/design-review.md) section 8: link, code-path diagram, then the State machines, Interfaces,
SOLID, Patterns, Reuse, and Blast radius bullets. Or: N/A — reason.>

---

## 5. Non-Functional Implications
Short summary, one line each. Full detail: `design.md`.
- **Project invariants:** one line per rule in `{{rules.invariants}}` the ticket touches — how it stays true.
- **Security & permissions:** <who can do what; data exposure>.
- **Reliability & failure modes:** <invalid input, retries, reconnects, empty states>.
- **Localization (i18n):** <keys added, locales> / N/A.
- **Platforms & compatibility:** <`{{ui.platforms}}`, deploy order, migrations> / N/A.

---

## 6. Implementation Plan (OpenSpec)

| Field | Value |
| :--- | :--- |
| Change | `openspec/changes/<change>/` |
| Files | [proposal.md](...) · [design.md](...) · [tasks.md](...) · specs: `<capability>`, ... |
| Validation | `openspec validate --strict`: PASS / FAIL (<n> errors) · Project rules: PASS / FAIL |
| Plan commit | `<short-sha>` (local, not pushed) |

| Layer | Tasks | What changes |
| :--- | :--- | :--- |
| 1. <LAYER> | 1.1–1.n | one line |
| 2. <LAYER> | ... | ... |

---

## 7. Open Questions
<One short Decision Brief per question: how it works today, the problem, the options with what each
gives and costs, and the Recommendation. Say which default `design.md` uses if the user does not
answer. If there are none: N/A — No open architectural questions.>

---

## Awaiting Your Approval

Please review the files above. You can also edit them directly, or give feedback on one section
(for example "Interfaces: split `PaymentPort` in two"). Every option except Proceed shows this report again.

1. **Proceed** — approve the plan. The agent validates it again and starts the implementation automatically.
2. **Refine** — request changes, or say that you edited the files. The agent updates them, validates them, and shows this report again.
3. **Clarify** — answer the open questions first.
4. **Blast radius** — analyze what else the change can affect or break, add it to `design.md`, and show this report again. <Only when a trigger fires.>

You can switch the model or the harness now. In the new session, say `Proceed <ID>` and it continues from these files.

**Recommendation:** <Proceed | Refine | Clarify | Blast radius> — <one-sentence reason based on the analysis above>.
````

**Check the report before sending it** (write it to `$SCRATCH/sdlc-ticket-kickoff-report.md`):
`output_lint.py --kind report` and `design_check.py report` on that file. Fix every `ERROR`. After a
Refine, Clarify, or Blast radius round, check the new report the same way: the feedback loop is in
[`design-review.md`](../sdlc-config/references/design-review.md) section 7.

### Diagram rules (section 1)

The diagram is **optional**. Add one only when a picture explains the change faster than the text.
When the Design Review is required, its code-path diagram (report section 4) is the diagram: do not
draw a second one here.

**Draw a diagram when** at least one is true:
- The change crosses layers or components (for example screen → API → service → database).
- Several roles interact across steps.
- State transitions change.

**Skip it when** the change is small or linear: one file or one layer, copy text, styling, config, a
simple bug fix, or a refactor with no behavior change. Do not write `N/A` for a skipped diagram.

**Pick the rendering:** `{{communication.diagram}}` decides. `visual`, `mermaid`, or `ascii` forces that
rendering (when the agent cannot do it, use ASCII and say so in one line). Any other value counts as
`auto`; say so in one line. `auto` or unset: pick from
what the current harness can show, and when you are not sure the chat draws Mermaid, use ASCII:
1. A visual / widget tool if available (with a one-line text summary in the report).
2. A fenced `mermaid` block if the chat renders Mermaid (`sequenceDiagram`, `stateDiagram-v2`, `flowchart`).
3. A plain ASCII diagram in a fenced `text` block for terminals or plain-text chats.

### STOP

> [!CAUTION]
> Do NOT modify application code until the user explicitly answers **Proceed** (gate `plan.approve`).
>
> **Auto mode** (`../sdlc-config/references/autonomy.md`): pass the gate and go to Phase 5.5 at once
> when validation passed and no Open Question is critical; show the report anyway, with
> `Auto: plan.approve → Proceed — <reason>`. Critical Open Questions stop here as Decision Briefs.
> A blast radius trigger (gate `design.blast_radius`) runs the analysis first; a breaking interface or
> state machine change in the Design Review is critical (`breaking_change`) and stops here.

---

## Phase 5.5: Approval → validate → implement

Triggered by **Proceed**, in this session or in a new one (Phase 0 routes a new session here).

1. **Ticket stage:** tracker `set-stage in_progress` (skip when already there).
2. **Reload the plan from the files:** read `proposal.md`, `design.md`, `tasks.md`, and every delta
   spec again. Check whether the user edited them after the plan commit:
   ```bash
   git status --porcelain openspec/changes/<change>/
   git diff <plan-commit> -- openspec/changes/<change>/
   ```
   If they did, the edited files are the plan. Mention the edits in one line.
3. **Validation loop (after approval):** run the three checks of Phase 4.3.
   - **Pass:** go to step 4 at once. Do not ask again.
   - **Fail:** fix format and structure problems yourself and run the checks again. If a fix would
     change scope, behavior, or a confirmed decision, ask the user one question at a time, each with a
     Decision Brief, then apply the answer and run the checks again (these are critical decisions:
     `scope_change` / `confirmed_decision`; auto mode stops for them too).
   - Stop after 3 rounds that still fail. Show the remaining errors and wait for the user.
   - If you changed any plan file, commit it (`OpenSpec plan: validation fixes`).
4. **Implement automatically:** follow `openspec-apply-change` (or the CLI steps in
   `../sdlc-config/references/openspec.md`): do `tasks.md` layer by layer, verify each task, and tick
   it `- [x]`. Delegate a layer to a sub-agent from `{{delegates}}` when the harness supports it.
5. **Review before close-out:** review the diff against `design.md`, the delta specs, the ticket's
   DoD, and the project rules (Phase 3 list). Confirm every task in `tasks.md` is ticked. When
   `{{repo.integration}}` is `direct`, set the ticket stage to `review` now. Then go to Phase 6.

---

## Phase 6: Close-out — commit, manual test or land

Runs when all tasks in `tasks.md` are done and self-verification passes.
All landing steps are in
[`../sdlc-config/references/integration.md`](../sdlc-config/references/integration.md).

1. **Verification gate** (Step 0, section 0.7). Long commands may run in the background. Any failure
   → fix it and run the gate again before continuing.
2. **Commit on the ticket branch:** check `git status`, then stage the code and the updated
   `openspec/changes/<change>/` files **by path**. Do not stage files that do not belong to this
   change. Message from `{{repo.commit_pattern}}`. When `{{rules.commit_groups}}` is set, make one
   commit per group that has changes.
3. **Offer the choice** (gates `manual_test` and `land`). Output the summary below, then the choice
   for `{{repo.integration}}` from `integration.md` ("Choice shown to the user before landing"). Do
   not push and do not archive before the answer. In auto mode, take the recommended option, write
   `Auto: land → <option> — <reason>`, and continue (a recommended manual test still needs the
   developer for the checks).

```markdown
### Implementation Complete

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Summary>](<ID-URL>) |
| **Branch** | `<branch>` (local) |
| **Commits** | `<short-sha>` — `<subject>` (one line each) |
| **OpenSpec Tasks** | `<N>/<N>` tasks complete (`tasks.md`) |
| **Verification Gate** | <each command: PASS> |
| **Manual Test** | Not run / `<passed>/<total>` checks passed (`<report path>`) |

<numbered options from integration.md>

**Recommendation:** <option> — <one-sentence reason>.
```

   - If the user chooses the manual test, follow [`sdlc-manual-test`](../sdlc-manual-test/SKILL.md),
     commit its report file (`openspec/changes/<change>/manual-checks-<id>.md`) if it is not committed
     yet, then show this choice again with the `Manual Test` row filled in.
4. **The user chooses to land, or auto mode passes gate `land`** (the choice is the approval; do not
   ask again, except the ready-or-draft question before a PR): follow the steps of the mode in
   `integration.md`:
   - `direct`: archive the change, squash-commit to `{{repo.default_branch}}`, push it, close the
     ticket, show the "Pushed to …" report.
   - `pr`: ask **ready for review or draft** (`integration.md`, "Ready or draft"), push the branch,
     create the PR (draft or ready, as answered), set the ticket to `review`, show the "PR Published"
     report.
     The archive, merge, and ticket close happen later in `sdlc-pr-review` close-out.
5. **The user chooses "Stay local":** stop. Say that nothing is pushed and the plan, branch, and
   tasks are still on disk for a later `Proceed <ID>` or `Continue <ID>`.

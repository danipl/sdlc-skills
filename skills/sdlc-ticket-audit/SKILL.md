---
name: "sdlc-ticket-audit"
description: "Audit a ticket BEFORE work starts — a single ticket, an epic with its subtasks, or one subtask, in GitHub Issues, GitLab Issues, Jira, Linear, YouTrack, or another board ('audit <ID>', 'revisa el ticket', 'revisa los tickets y el ADR', 'is this ticket still worth doing', 'should this be an epic', '/sdlc-ticket-audit'). Explains in plain English what the ticket asks for and what already exists in the code, then makes two decisions with reasons: (1) keep, update, or close the ticket; (2) one ticket or epic + subtasks, sized so each piece fits one AI agent session. Also checks subtask links, ADR decision coverage, project invariants, and OpenSpec alignment. Read-only until the user approves. Not for creating tickets (sdlc-ticket-create) or implementing them (sdlc-ticket-kickoff)."
user-invocable: true
triggers:
  - "audit ticket"
  - "audit tickets"
  - "revisa el ticket"
  - "revisa los tickets"
  - "revisa el adr"
  - "review the tickets"
  - "cross-check adr"
  - "verifica los subtasks"
  - "is this ticket still needed"
  - "should this be an epic"
  - "/sdlc-ticket-audit"
---

# SDLC Ticket Audit

Part: Define · Guards: `ticket.update`, `research` · [Principles](../sdlc-config/references/principles.md)

> **Step 0 (mandatory, before anything else):** follow
> [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md). It starts with the
> configuration gate: `sdlc_config.py ready --skill sdlc-ticket-audit`. When the result is `NOT_READY`, stop,
> hand off to `sdlc-config`, and resume this request when the config is ready.
>
> **Output standard (mandatory):** every output follows
> [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md):
> the fixed report skeleton (title, TL;DR with a status, facts table, fixed sections, `Next step` or
> `Recommendation` last), plain English, no AI slop, and findings as What / Why it matters / Fix.
> Lint artifacts, report files, and commit messages with `output_lint.py` before writing or sending them.

This skill answers three questions about a ticket before anyone works on it:

1. **What does it ask for, and what already exists?** (context)
2. **Is it worth doing as written?** (Decision 1: keep, update, or close)
3. **Is it the right size?** (Decision 2: one ticket, or an epic with subtasks)

It works for a single ticket, an epic with subtasks, or one subtask.
It is **read-only** (except the Context Brief of section 1.2) until the user approves the proposed changes (gate `ticket.update`; in auto
mode it applies them, except closing a ticket without the work, which is critical `close_without_work`).

---

## 0. Where this skill sits

| Stage | Skill | Job |
| :--- | :--- | :--- |
| Idea not decided yet | `sdlc-grill` | Ask questions until the design is clear |
| Understand a ticket | `sdlc-ticket-research` | Background, current code, impact, open questions (Context Brief) |
| Write a new ticket | `sdlc-ticket-create` | Create the ticket or epic |
| **Check a ticket before work** | **`sdlc-ticket-audit`** | **Context, keep/update/close, right size** |
| Build the ticket | `sdlc-ticket-kickoff` | Branch, plan, OpenSpec change, code, landing |
| Build a whole epic | `sdlc-epic-delivery` | Every subtask, in waves |

If the audit finds open design questions that only the user can answer, hand off to `sdlc-grill`.
If the verdict is KEEP and the size is right, the next step is `sdlc-ticket-kickoff`.

### 0.1 How this fits the OpenSpec workflow

OpenSpec basics are in [`../sdlc-config/references/openspec.md`](../sdlc-config/references/openspec.md).
In short: a **change** is one folder `openspec/changes/<name>/` (proposal, delta specs, design,
tasks); the **living specs** in `openspec/specs/` describe what the product does today; archiving a
change merges its delta specs into the living specs.

| OpenSpec step | Command / skill | Link to this audit |
| :--- | :--- | :--- |
| Explore an idea | `/opsx:explore` · `openspec-explore` | Use instead of the audit when there is no clear ticket yet |
| Propose a change | `sdlc-ticket-kickoff` Phase 4 | The audit runs **before** this. It decides if a change should exist and how many |
| Revise a change | `/opsx:update` · `openspec-update-change` | Use when the audit says UPDATE and a change for the ticket already exists |
| Implement | `/opsx:apply` · `openspec-apply-change` | Not part of the audit |
| Archive | `/opsx:archive` · `openspec-archive-change` | An archived change for the ticket is strong evidence the work is done |

**Main rule: one ticket (or one subtask) = one OpenSpec change.** An epic never gets a single change
for all its subtasks. So Decision 2 also decides how many OpenSpec changes the work will produce.

---

## 1. Read the ticket(s)

Use the tracker operations: `read`, `comments`, `children` (epic), `parent` (subtask), `search`.
Read every ADR the ticket links (tracker `read-adr`, or the file under `{{adr.path}}`).

### 1.1 Find out what kind of ticket it is

| Mode | How to detect | What to read |
| :--- | :--- | :--- |
| **Single ticket** | Not an epic (no epic label, title does not start with `[Epic]`, no children) and no parent | The ticket, its comments, any ADR it links |
| **Epic** | Epic label, `[Epic]` title, or has children | The epic, every child (and any ticket listed in its Scope / task list), comments, the ADR |
| **Subtask** | Has a parent (tracker `parent`, or `Part of …` in the body) | The subtask, its parent epic, sibling subtask titles, the ADR |

In **Subtask** mode, audit the subtask, but also say in section 4 whether the subtask is the right
size inside its epic. Offer a full epic audit as an option in section 7.

### 1.2 Research gate (gate `research`)

Follow [`research-gate.md`](../sdlc-config/references/research-gate.md). It reuses a fresh Context
Brief, runs `sdlc-ticket-research` in embedded mode when signals show missing context, asks, or skips,
in one line. The brief is the only file the audit may write before approval. For an epic, run the gate
once: one question covers every subtask with a signal. With a brief, section 2 starts from its
"How the code works today", "Background and history", and "Impact map" sections and checks only what
changed since its `Base commit`.

---

## 2. Find out where the project stands today

Never trust that the code still matches the day the ticket was written. For each item in the
ticket's **Scope** and **Definition of Done** (for an epic: each subtask), check the repository:

1. **Code:** use CodeGraph (`codegraph_explore`) first when `.codegraph/` exists, then `grep` / file
   reads. Look for the modules, contracts, screens, and tests the ticket mentions.
2. **OpenSpec — use the `openspec` CLI, not raw file reads.** Read-only commands only (see 2.1).
3. **Git:** `git log --oneline --all --grep "<ID>"` (and `--grep "#<n>"` for GitHub / GitLab Issues), plus `git log`
   on the main files involved.
4. **Other tickets:** tracker `search` with 2–3 key words, to find duplicates, tickets that already
   did part of the work, or tickets that replace this one.

### 2.1 OpenSpec commands (read-only)

| # | Command | What it tells you |
| :--- | :--- | :--- |
| 1 | `openspec context --json` | The OpenSpec root. No root → skip the OpenSpec part, say so, never run `openspec init` |
| 2 | `openspec list --specs --json` | The living spec capabilities and their requirement counts |
| 3 | `openspec show "<spec-id>" --type spec --json --no-scenarios` | Short view: purpose and requirement texts. Use it to pick the related specs |
| 4 | `openspec show "<spec-id>" --type spec` | Full spec with scenarios. Read this for every related spec before saying a ticket is covered or conflicts |
| 5 | `openspec list --json` | Active changes. Match `<id>-…` ignoring case |
| 6 | `openspec list --archived --json` | Archived changes (`YYYY-MM-DD-<id>-…`). A match means the ticket was already built |
| 7 | `openspec status --change "<name>" --json` | For an active change: which artifacts exist and are done |
| 8 | `openspec show "<name>" --type change --json --deltas-only` | For an **active** change: which requirements it adds, modifies, or removes. For archived ones, read `openspec/changes/archive/<name>/proposal.md` and its `specs/` |
| 9 | `openspec validate "<name>" --strict` | For an active change: whether its artifacts are valid |

Rules:
- Never run commands that write: `openspec new change`, `archive`, `init`, `update`, or edits under
  `openspec/`. Those steps belong to kickoff and the `/opsx:*` commands.
- Search related tickets' ids too (for example the epic's other subtasks).
- Add `--store {{openspec.store}}` when it is set.

Give each item exactly one status:

| Status | Meaning |
| :--- | :--- |
| `Done` | The code already does this. Cite `file:line` or the commit. |
| `Partly done` | Some of it exists. Say what is missing. |
| `Not started` | Nothing exists yet. |
| `Conflicts` | The code, a spec, or an ADR now says something different. Say what. |
| `Unclear` | The ticket is too vague to check. Say what is missing. |

Every status needs evidence: a file path, spec path, commit, or ticket id. "Seems done" is not evidence.

---

## 3. Decision 1 — Keep, update, or close

Make this decision first. If the answer is CLOSE, skip Decision 2.

| Verdict | Choose it when | Typical evidence |
| :--- | :--- | :--- |
| **CLOSE** | Any one of these is true: (a) all Scope items are `Done` (for example an archived OpenSpec change already covers them); (b) another open ticket covers the same work; (c) a later ADR, spec, or product decision removed the need; (d) the benefit is too small for the cost — no user, security, or developer-time gain you can name; (e) it is based on a wrong assumption about the code. | Commit or file that already does it; duplicate ticket id; ADR that replaced it |
| **UPDATE** | The goal is still worth it, but the ticket text is wrong or weak: some items are `Done` or `Conflicts`; paths or names are out of date; the Definition of Done cannot be tested; required sections are missing (Problem, Goal, Scope, Out of Scope, Definition of Done, AI Agent Prompt); dependencies point to closed or wrong tickets. | Old text → correct text, with the file or spec that proves it |
| **KEEP** | The goal is still worth it, the Scope matches the code today, and every Definition of Done item can be tested. | Section 2 shows only `Not started` items with clear text |

Rules:
- When two verdicts fit, the stronger one wins: CLOSE > UPDATE > KEEP.
- For CLOSE (d), name the cost and the missing benefit in concrete terms. Do not close only because
  the work is hard.
- For an epic, give one verdict for the epic and one per subtask. A subtask can be CLOSE while the
  epic is KEEP.
- For UPDATE, list each exact change as `before → after`. Do not just say "improve the description".
- For UPDATE when an active OpenSpec change for the ticket exists: the change must be revised too,
  with `/opsx:update`, so the ticket and the change say the same thing. List that as a proposed change.
- For CLOSE when an active OpenSpec change exists: never delete it. Ask the user whether to archive it
  (if all tasks are done) or leave it for them to remove.
- When the ticket goal is right but it contradicts a living spec, the verdict is UPDATE: the ticket
  must say that its change will need `MODIFIED` or `REMOVED` requirements for that spec.

---

## 4. Decision 2 — One ticket, or epic + subtasks

### 4.1 Why size matters (explain this in plain English in the report)

An AI agent works on one ticket inside one session. Everything it reads — the ticket, specs, source
files, test output — goes into its **context window** (the limited working memory the agent has in
one session). When a ticket needs more than fits comfortably:

- the agent has to read many unrelated files, and early details get crowded out or forgotten;
- it misses requirements, makes edits that do not match each other, and its review is weaker;
- one large commit or pull request is hard for a human to review and hard to roll back.

When a ticket is split **too much**, the opposite happens: each small subtask makes a new agent
re-read the same files, pieces cannot be tested alone, and the work spreads over many commits.

**Target:** one ticket (or one subtask) = one OpenSpec change = one focused agent session = one
deliverable that can be tested on its own.

Think about the OpenSpec change the ticket will produce: its `tasks.md` follows the layer order of
`{{layers}}`. If that `tasks.md` would be long, or its delta specs would touch many capabilities,
the ticket is too big for one change.

### 4.2 Measure the size

Estimate each signal from section 2 (the files you found, the specs involved). Show the numbers in
the report, not just the result.

| Signal | One ticket is fine when | Split when |
| :--- | :--- | :--- |
| **Separate outcomes** (things a tester can check on their own) | 1 | 2 or more that can ship separately |
| **Files to change** | about 12 or fewer | more than about 12 |
| **Files the agent must read first** (code + specs + ADR) | about 20 or fewer | more than about 20, or many unrelated areas |
| **Layers** (`{{layers}}` codes) | the layers of one small feature, end to end | 3 or more heavy layers, or a big overhaul of one layer |
| **Spec capabilities touched** | 1–2 | 3 or more |
| **Tasks in the change's `tasks.md`** (estimate) | about 15 or fewer | more than about 15 |
| **Open design decisions** | none, or small ones the ticket answers | decisions shared by several parts (needs an ADR) |
| **Order of delivery** | everything can land at once | part B can only start after part A has landed |

All layers of one small feature still fit one ticket; when `{{rules.commit_groups}}` is set, its
commits stay separate per group on the branch.

### 4.3 Decide

- **SINGLE TICKET** — every signal is in the "fine" column.
- **EPIC + SUBTASKS** — at least one of: 2+ separate outcomes, a required delivery order, or an
  ADR-level decision; **or** 2+ other signals in the "split" column.
- When the signals disagree, pick the option where each piece passes the "fine" column on its own.

For an **existing epic**, the verdict is one of:

| Verdict | When |
| :--- | :--- |
| `KEEP STRUCTURE` | Every subtask passes the "fine" column and can be tested alone |
| `SPLIT <subtask>` | A subtask fails the "fine" column |
| `MERGE <subtasks>` | Subtasks change 1–3 files each, read the same files, and cannot be tested alone |
| `COLLAPSE TO SINGLE TICKET` | The whole epic passes the "fine" column (often: 2 small subtasks) |

### 4.4 Shape the subtasks

When you propose subtasks, each one must:
- have one outcome a tester can check;
- name its layer and follow the `sdlc-ticket-create` naming: `<EpicCode>.<n> <LAYER>: <Summary>`;
- list what it depends on (usually in `{{layers}}` order);
- show its own size estimate (files to read, files to change);
- name the living spec capabilities its own OpenSpec change will touch;
- not repeat work of another subtask.

---

## 5. Consistency checks

Run every check. Mark a check `N/A` with a reason when it does not apply (for example, single ticket
with no ADR). Never drop a row — the table always has the same rows.

| # | Check | What passes |
| :--- | :--- | :--- |
| 1 | **Required sections** | Problem, Goal, Scope, Out of Scope, Definition of Done present; DoD items can be tested |
| 2 | **AI Agent Prompt** | One `## AI Agent Prompt` at the end, in one fenced block, paths match the code today |
| 3 | **Subtask links** | Each subtask is linked to the epic (tracker `children`) and the epic's task list names it |
| 4 | **ADR ticket list** | The ADR's ticket table lists every subtask (subtasks added later are often missing) |
| 5 | **Decision coverage** | Each ADR decision (`D1`…`Dn`) is covered by a ticket; each ticket traces back to a decision |
| 6 | **Dependencies** | The epic's order matches each ticket's `Dependencies` section (the ticket's own section wins) |
| 7 | **Contradictions** | Follow the main flow end to end; no step needs something another step forbids |
| 8 | **Project rules** | The ticket respects `{{rules.invariants}}`, `{{rules.data_model}}`, and `{{rules.ui}}`; it names both sides of any `{{rules.paired_files}}` it touches; copy follows `{{i18n.rule}}` when `{{i18n.enabled}}` |
| 9 | **OpenSpec alignment** | No conflict with the living specs; if the ticket changes required behavior, it says so (`MODIFIED` / `REMOVED Requirements`) |
| 10 | **OpenSpec change state** | No archived change already did this work; an active change for the ticket (if any) matches the ticket and passes `openspec validate <name> --strict` |
| 11 | **Confirmed decisions** | Scope, Out of Scope, and DoD do not contradict a row of the ticket's own `## Decisions` table ([`ticket-decisions.md`](../sdlc-config/references/ticket-decisions.md)); `N/A` when there is no table |

---

## 6. Report — always this format

Use this template every time, for every mode. Keep the section numbers and titles. Never add, drop,
or reorder sections. When a section does not apply, write one line saying why (for example
`Skipped — Decision 1 is CLOSE.`).

Writing rules for this report:
- Write for a person who has not read the ticket. Sections 1–2 must make sense without opening the tracker.
- Short sentences. One idea per sentence. Active voice.
- No filler or hype words (see the communication standard).
- Every claim about the code has evidence (path, commit, ticket id).
- Explain "context window" in a few words the first time it appears.
- Bad: *"This epic holistically addresses the concerns and is well-scoped."*
  Good: *"The epic has 3 subtasks. Each changes 4–9 files and can be tested alone, so each fits one agent session."*

```markdown
# Ticket Audit: [<ID>] <Title>

> **TL;DR** — NEEDS YOUR DECISION: <KEEP | UPDATE | CLOSE> and <SINGLE TICKET | EPIC + N SUBTASKS | KEEP STRUCTURE | …>, because <main reason in a few words>. **You need to:** <approve the changes in section 7 | nothing>.

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Title>](<ID-URL>) |
| **Mode** | Single ticket / Epic with N subtasks / Subtask of [<EPIC-ID>](<url>) |
| **State · Stage** | `OPEN` · `<stage>` |
| **ADR** | [<ADR file or article>](<link>) / None |
| **Research** | [`<id>.md`](<brief path>) / Skipped — <reason> |

## 1. What this ticket asks for
<3–5 short sentences, plain English, no code names unless needed:
what problem exists today, who has it (one of the project roles, or a developer),
what will be different when the ticket is done.>

## 2. Where the project stands today
<One sentence: "X of Y items already exist in the code.">

| Ticket item | Status | Evidence |
| :--- | :--- | :--- |
| <Scope or DoD item, or subtask code> | `Done` / `Partly done` / `Not started` / `Conflicts` / `Unclear` | `path/file:42`, commit `abc1234`, [<ID>](url), `openspec/specs/x/spec.md` |

**OpenSpec state:**
| Item | Value |
| :--- | :--- |
| Related living specs | `<spec>` (N req.), `<spec>` (M req.) |
| Active change for this ticket | `<id>-<slug>` (artifacts: 4/4 done, validate: pass) / None |
| Archived change for this ticket | `YYYY-MM-DD-<id>-<slug>` / None |
| Spec conflicts | <spec + requirement name it contradicts> / None |

**Related work:** <other tickets, open or archived OpenSpec changes in the same area — or "None found (searched: <words>)".>

## 3. Decision 1 — Keep, update, or close
**Verdict: <KEEP | UPDATE | CLOSE>**

Why:
- <reason 1, with evidence>
- <reason 2, with evidence>

<If UPDATE — exact changes:>
| Part of the ticket | Now says | Should say | Why |
| :--- | :--- | :--- | :--- |

<If epic — one row per subtask:>
| Subtask | Verdict | Reason |
| :--- | :--- | :--- |

## 4. Decision 2 — One ticket or epic + subtasks
**Verdict: <SINGLE TICKET | EPIC + N SUBTASKS | KEEP STRUCTURE | SPLIT … | MERGE … | COLLAPSE TO SINGLE TICKET>**
<or: `Skipped — Decision 1 is CLOSE.`>

| Signal | Measured | Limit for one ticket | Result |
| :--- | :--- | :--- | :--- |
| Separate outcomes | 1 | 1 | Fine |
| Files to change | ~8 | ~12 | Fine |
| Files to read first | ~15 | ~20 | Fine |
| Layers | <codes> | one small feature | Fine |
| Spec capabilities | 1 | 1–2 | Fine |
| Open design decisions | 0 | 0 | Fine |
| Order of delivery | at once | at once | Fine |

Why (context window): <2–3 sentences. Say how much one agent session must read and change, and
why that fits or does not fit. Name the risk of the other option.>

<If epic — proposed or corrected breakdown:>
| Code | Layer | Summary | Reads ~ | Changes ~ | Specs touched | Depends on | Tested alone? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |

OpenSpec changes this will produce: <N> (one per ticket or subtask).

## 5. Consistency checks
| # | Check | Result | Evidence |
| :--- | :--- | :--- | :--- |
| 1 | Required sections | `PASS` / `FAIL` / `N/A` | |
| 2 | AI Agent Prompt | | |
| 3 | Subtask links | | |
| 4 | ADR ticket list | | |
| 5 | Decision coverage | | |
| 6 | Dependencies | | |
| 7 | Contradictions | | |
| 8 | Project rules | | |
| 9 | OpenSpec alignment | | |
| 10 | OpenSpec change state | | |
| 11 | Confirmed decisions | | |

## 6. Problems found
**Blockers** (must fix before work starts):
1. <title> — [<ID>](url). What: <found>. Why it matters: <impact>. Fix: <expected state>.
<or `None.`>

**Warnings** (should fix, not blocking):
1. <title> — [<ID>](url). What: <found>. Why it matters: <risk>. Fix: <change>.
<or `None.`>

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

## 7. Recommendation and next step
Proposed changes (nothing is changed until you approve):
1. <exact action, for example "Comment the reason and close <ID> as not planned">
2. <…>
<or `No changes needed.`>

Next step in the OpenSpec workflow: <one of the rows in the table below>

Options:
1. <Apply all changes, then start `sdlc-ticket-kickoff` on <ID>> (Recommended)
2. <alternative>
3. <Change nothing>

**Recommendation:** <option 1> — <one-sentence reason based on the evidence above>.
```

### 6.1 Next step table

Pick the next step from this table. Always name it in report section 7:

| Audit result | Next step |
| :--- | :--- |
| Open design questions | `sdlc-grill`, or `/opsx:explore` if the idea itself is still open |
| KEEP or UPDATE, no change exists yet | `sdlc-ticket-kickoff <ID>` (creates the OpenSpec change, then applies it) |
| UPDATE, an active change exists | Update the ticket, then `/opsx:update <change>` to keep the change in line |
| KEEP, an active change exists and validates | Continue with `sdlc-ticket-kickoff <ID>` (it resumes the change) |
| Active change exists with all tasks done | `sdlc-ticket-kickoff <ID>` Phase 6 (landing archives the change) |
| EPIC + SUBTASKS | Restructure first (section 8), then `sdlc-ticket-kickoff` on the first subtask in dependency order, or `sdlc-epic-delivery` for the whole epic |
| CLOSE | Close the ticket (section 8). No OpenSpec step |

---

## 8. Apply the approved changes

Only after the user approves (or auto mode passes gate `ticket.update`), and only the changes they
approved. A CLOSE without the work, or dropping a subtask, always asks (critical `close_without_work`).

1. **Snapshot first:** save every ticket body you will edit to `$SCRATCH/audit-snapshot-<id>.json`,
   so you can restore it.
2. **UPDATE:** tracker `edit` with the new body. Keep the `sdlc-ticket-create` description structure
   and AI Agent Prompt rules. If an active OpenSpec change exists for the ticket, run
   `openspec-update-change` (`/opsx:update <change>`) so the change matches the new ticket text, and
   finish with `openspec validate <change> --strict`.
3. **CLOSE:**
   - Already implemented: comment `Closed by ticket audit — already implemented. Evidence: <links>.`,
     then tracker `close-done`.
   - Duplicate or won't do: comment `Closed without implementation by ticket audit: <reason>. Evidence: <links>.`
     (name the duplicate), then tracker `close-not-planned`.
4. **Single ticket → epic:** create the new subtasks with `sdlc-ticket-create` (naming, fields,
   quality gate). Rename the original to `[Epic] <Code> — <Title>`, mark it as an epic, and cut its
   body down to the goal, the subtask checklist, and the Definition of Done for the whole feature.
5. **Epic restructure (SPLIT / MERGE / COLLAPSE):** create new tickets with `sdlc-ticket-create`;
   close replaced subtasks using step 3 with a comment that links the replacement.
6. **Subtask links:** tracker `link-child`, then verify with `children`.
7. **ADR:** edit the ADR (file under `{{adr.path}}` or tracker article). For a file, commit it on a
   branch or report the diff for the user.
8. **Verify:** re-read each changed ticket (tracker `read`, `children`).
   Report what changed in a short table: ticket, change, result.

---
name: "sdlc-grill"
description: "Use this skill whenever a user wants an idea, feature, plan, ticket, or design stress-tested before it becomes a ticket or an OpenSpec change — e.g. 'grill me', 'grill this', 'stress-test this idea', 'challenge this plan', 'poke holes in this', 'what am I missing', 'machácame', 'cuestiona esto', 'ponlo a prueba', '/sdlc-grill'. Read-only interrogation: walks a decision tree (scope, actors and permissions, data and state, contracts between parts, project invariants, UI and layout, copy and i18n, failure modes, rollout, verifiability, plus project branches from .agents/sdlc.yaml) one question at a time with grounded recommendations, until every branch is resolved or explicitly deferred, then emits a Decision Record and hands off to sdlc-ticket-create or back to sdlc-ticket-kickoff. Not for open-ended brainstorming (openspec-explore) or for auditing existing tickets against an ADR (sdlc-ticket-audit)."
user-invocable: true
triggers:
  - "grill me"
  - "grill this"
  - "stress-test this"
  - "challenge this plan"
  - "poke holes"
  - "what am I missing"
  - "machácame"
  - "cuestiona esto"
  - "ponlo a prueba"
  - "/sdlc-grill"
metadata:
  stage: "Stage 0: Idea grilling (before sdlc-ticket-create, or inside sdlc-ticket-kickoff)"
  language_policy: "Converse in the user's language; Decision Record in project.artifact_language"
---

# SDLC Grill

Part: Define · Guards: `decision` · [Principles](../sdlc-config/references/principles.md)

> **Step 0 (mandatory, before anything else):** follow
> [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md). It starts with the
> configuration gate: `sdlc_config.py ready --skill sdlc-grill`. When the result is `NOT_READY`, stop,
> hand off to `sdlc-config`, and resume this request when the config is ready.
>
> **Output standard (mandatory):** every output follows
> [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md):
> the fixed report skeleton (title, TL;DR with a status, facts table, fixed sections, `Next step` or
> `Recommendation` last), plain English, no AI slop, and findings as What / Why it matters / Fix.
> Lint artifacts, report files, and commit messages with `output_lint.py` before writing or sending them.

Relentless, read-only interrogation of an idea, plan, or ticket until every decision it depends on is
either confirmed or deliberately deferred. The output is a **Decision Record** that feeds
`sdlc-ticket-create` (new work) or `sdlc-ticket-kickoff` (existing ticket).

> **Grill vs Explore:** `openspec-explore` is an open-ended thinking partner: it follows threads and
> lets the user stop whenever they feel clear. `sdlc-grill` is the opposite stance: it drives a fixed
> decision tree, pushes back on vague answers, and does not finish until every branch has a status.
> Use explore to find the idea; use the grill to harden it.

```mermaid
graph TD
    A["Trigger: idea, plan, or ticket id"] --> B["Phase 1: Ground in code, specs, and ticket"]
    B --> C["Phase 2: Build the decision tree"]
    C --> D["Phase 3: Grill loop - one question at a time"]
    D -->|Answer changes upstream decision| C
    D -->|Every branch resolved or deferred| E["Phase 4: Decision Record"]
    E --> F{"Phase 5: Hand-off (ask first)"}
    F -->|No ticket yet| G["sdlc-ticket-create"]
    F -->|Called from kickoff| H["Back to sdlc-ticket-kickoff Phase 4"]
    F -->|Change already exists| I["openspec-update-change"]
```

---

## Core principles

1. **Read-only:** never edit code, write files, run mutating commands, or change tickets. Reading
   code, specs, tickets, and ADRs is allowed without confirmation.
2. **Evidence before questions:** never ask the user a fact you can check in the code,
   `openspec/specs/`, `openspec/config.yaml`, `.agents/sdlc.yaml`, or the ticket. Ask only what only
   the user can decide.
3. **One question at a time:** each question states why it matters, which decision it settles, the
   evidence found, and your recommendation with alternatives. Batch only if the user asks for it.
4. **No premature finish:** the grill ends only when every branch of the decision tree is
   `Confirmed`, `Default`, `Deferred`, or `N/A`. "Sounds good" to a vague question is not an answer:
   restate the concrete decision and ask again.
5. **Deferral is explicit:** the user may defer any question. A deferred question is recorded with its
   reason and the point by which it must be answered; it is never silently dropped.
6. **Never shortcut the SDLC:** do not run `openspec new change` or `/openspec-propose` from here.
   OpenSpec changes are written by `sdlc-ticket-kickoff` Phase 4 against a ticket.

---

## Phase 1: Ground the subject

1. **Identify the subject:** a free-form idea, a pasted plan, or a ticket id. For a ticket, run
   tracker `read` and `comments`, and read every linked ADR.
2. **Load project constraints:** `openspec/config.yaml` (`context`, `rules`) and the `rules`, `ui`,
   and `i18n` sections of `.agents/sdlc.yaml`. Treat them as constraints. Do not copy them into the
   conversation.
3. **Load living specs:** `openspec list --specs`, then read in full every spec the subject touches
   (`openspec show "<spec-id>" --type spec`).
4. **Check changes in progress:** `openspec list --json`; read the `proposal.md` of any active change
   that overlaps the subject. If one already covers it, say so with its name and status, grill
   against that change, and make the hand-off `openspec-update-change` on it instead of a new ticket.
5. **Inspect the code:** locate the modules, handlers, contracts, and screens the subject would touch
   (use `{{layers}}` paths as a map). Note prior partial implementations and drift.
6. **Open with a short grounding summary** (5 lines max): what exists today, what the subject would
   change, which specs are in play, and any overlapping change in progress.

---

## Phase 2: Build the decision tree

Walk the **grill checklist** below and keep only the branches that matter for this subject (mark the
rest `N/A` with a one-line reason). Order branches by dependency: outcome and scope before data and
rules, data and rules before contracts, contracts before UI.

Show the tree once, then keep it updated as a status table:

```text
| #  | Branch                     | Status     | Decision / Note                          |
|----|----------------------------|------------|------------------------------------------|
| 1  | Outcome & scope            | Confirmed  | Host can enable a short game in the lobby |
| 2  | Actors & permissions       | Open       |                                          |
| 3  | Project invariants         | Default    | Filtering stays in the one module allowed |
| 4  | Contracts & sync           | Deferred   | Until kickoff: settings payload shape    |
| 5  | Assets & media             | N/A        | No new images needed                     |
```

Statuses: `Open`, `Confirmed` (user decided), `Default` (user accepted your recommendation),
`Deferred` (user chose to postpone), `N/A` (does not apply, with reason).

### Grill checklist

1. **Outcome & scope:** What outcome, visible to one of `{{project.roles}}`, proves this is done? What
   is explicitly out of scope? Is this one ticket or an epic with subtasks (use the
   `sdlc-ticket-audit` sizing rules)?
2. **Actors & permissions:** Which of `{{project.roles}}` act? Which actions are limited to one role?
   Where is that limit enforced today (`file:line`), and where must it be enforced for this subject?
3. **Data, rules & state:** Which data, business rules, or state transitions change? Check
   `{{rules.data_model}}`. Are existing records, sessions, or variants affected?
4. **Project invariants:** For each rule in `{{rules.invariants}}` that the subject touches: does the
   subject keep it? Say how, with evidence.
5. **Contracts & sync:** Do APIs, messages, schemas, or shared types change? For each group in
   `{{rules.paired_files}}` the subject touches, both sides must change together — name them.
6. **UI, layout & platforms** (when `{{ui.enabled}}`): Which of `{{ui.screens}}` and components
   change? How does it behave at each of `{{ui.breakpoints}}` and on each of `{{ui.platforms}}`?
   Does it respect `{{rules.ui}}` and `{{ui.style_rules}}`?
7. **Assets & media:** Any new images, icons, or files? Where do they live and how are they loaded?
8. **Copy & i18n** (when `{{i18n.enabled}}`): `{{i18n.rule}}`. Which keys are new? Which locales in
   `{{i18n.locales}}` need them?
9. **Failure modes:** Invalid input, races, timeouts, dropped connections, empty and full states, and
   what the user sees when each happens.
10. **Rollout & compatibility:** Must parts deploy together? Migrations? Config or `.env.example`
    changes? Effect on running sessions or existing data?
11. **Verifiability:** How is each Definition of Done item tested (the commands in `{{commands.test}}`,
    a manual test)? Which OpenSpec scenarios (WHEN/THEN) will the delta spec need?
12. **Project branches:** every entry in `{{rules.grill_branches}}` is one more branch.

---

## Phase 3: The grill loop

Ask about the first `Open` branch whose dependencies are settled. Every question is a
[Decision Brief](../sdlc-config/references/decision-brief.md) in short form:

```text
[Branch 2 - Actors & permissions] (illustrative example: check every fact in the real code before stating it)
Why I ask: decides whether only the host can change the room settings, or any player in the lobby.
How it works today: <read the code, then state what is enforced today and where (file:line)>.
The problem: if any player can change settings while others join, people start a game with rules they did not expect.
Options:
  1. Host only (Recommended) — the backend checks the caller is the host; matches how "Start game" works.
  2. Any player — simpler UI; but players can override each other.
Recommendation: 1 — matches the existing host authority.
Question: Should only the host change room settings, or any player in the lobby?
```

- Check every fact you state; write "not checked" for anything you did not read in this session.
- Start from what the user sees or cannot do; explain each project term the first time.
- Give a concrete example of the problem, and the cost and limits of every option, the recommended
  one included. Say when an option grows the ticket's scope.
- If you use a question tool, send the brief in the chat first. The question text and option
  descriptions must also make sense alone, in short form.

**Auto mode** (`../sdlc-config/references/autonomy.md`): when the user asked for the grill directly,
always ask — being questioned is what they asked for. When kickoff or epic-delivery calls the grill
and auto mode is on, mark each non-critical branch `Default (auto)` with your recommendation, ask only
the critical ones (gate `decision`), and list the defaults in the Decision Record.

Handling answers:

- **Concrete answer:** mark `Confirmed`, restate the decision in one line.
- **"Go with your recommendation":** mark `Default`.
- **"Defer" / "later" / "not now":** mark `Deferred`, record the reason and when it must be answered
  (`before kickoff`, `before implementation`, `before release`).
- **Vague answer:** do not accept it. Restate the two or three concrete options and ask again.
- **Contradiction with an earlier decision or a spec:** say so with evidence, and reopen the affected
  branches.
- **Answer that changes an upstream decision:** revisit every downstream branch that depended on it.

Refresh the status table every few questions so the user can see what is left.

---

## Phase 4: Decision Record

When every branch has a non-`Open` status, emit exactly this schema (in
`{{project.artifact_language}}`):

````markdown
# Decision Record: <Subject>

> **TL;DR** — DONE: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

## Summary
<2-3 sentences: the hardened idea and its boundaries.>

## Confirmed Decisions
| # | Branch | Decision | Evidence / Rationale |
|---|--------|----------|----------------------|

## Accepted Defaults
| # | Branch | Default | Why it fits |
|---|--------|---------|-------------|

## Deferred Questions
| # | Branch | Question | Reason deferred | Answer before |
|---|--------|----------|-----------------|---------------|

## Out of Scope
- <item>

## Risks
- <risk and mitigation>

## Proposed Ticket Shape
- **Type:** Task / Bug / Epic with subtasks
- **Specs affected:** <capability paths, or skip_specs: true>
- **Definition of Done (draft):**
  - <criterion>

## Decisions
N/A — the decisions are in Confirmed Decisions, Accepted Defaults, and Deferred Questions above.

**Next step:** <hand-off from Phase 5, e.g. "create the ticket with `sdlc-ticket-create`">.
````

Sections with nothing to report contain `N/A`.

---

## Phase 5: Hand-off (ask first, never silently)

End the question with `**Recommendation:** <hand-off target> — <reason>` (for example:
"`sdlc-ticket-create` — every branch is resolved and no ticket exists yet").

- **No ticket yet:** offer `sdlc-ticket-create`. The Decision Record maps onto the ticket: Confirmed
  Decisions and Accepted Defaults → the ticket's `## Decisions` table
  ([`ticket-decisions.md`](../sdlc-config/references/ticket-decisions.md)), and Problem / Goal / Scope
  as needed; Summary → Problem / Goal; Out of Scope → Out of Scope; draft DoD → Definition of Done;
  Deferred Questions → the ticket's `## Open Questions` section.
- **Invoked from `sdlc-ticket-kickoff`:** return to kickoff Phase 4. Confirmed decisions and defaults
  shape the OpenSpec change files; deferred questions go into `design.md` Open Questions and report
  section 7.
- **An OpenSpec change already exists:** offer `openspec-update-change` to fold the decisions into
  `proposal.md`, `design.md`, specs, and tasks.

---
name: sdlc-pr-feedback
description: "Use this skill whenever review feedback or pull request (PR) review comments are received on session work — e.g. 'review feedback', 'PR feedback', 'the reviewer said', 'address the review', 'revisa el feedback', 'comentarios de la review', '/sdlc-pr-feedback', or pasted reviewer comments. Checks each point against the code, openspec/specs/, the project rules in .agents/sdlc.yaml, and the ticket's OpenSpec change (proposal scope, design decisions, delta spec scenarios), gives each one a verdict (Accept / Reject / Partial / Defer) with a short technical reason, and waits for explicit approval; then updates and validates the OpenSpec change, applies the fixes, verifies, and commits on the ticket branch."
user-invocable: true
triggers:
  - "review feedback"
  - "pr feedback"
  - "pull request review"
  - "analyze review"
  - "revisa el feedback"
  - "comentarios de la review"
  - "reviewer feedback"
  - "reviewer comments"
  - "address review"
  - "/sdlc-pr-feedback"
metadata:
  language_policy: "Analysis, code, plans, and commits in project.artifact_language"
---

# SDLC PR Feedback

Part: Evaluate · Guards: `feedback.apply` · [Principles](../sdlc-config/references/principles.md)

> **Step 0 (mandatory, before anything else):** follow
> [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md). It starts with the
> configuration gate: `sdlc_config.py ready --skill sdlc-pr-feedback`. When the result is `NOT_READY`, stop,
> hand off to `sdlc-config`, and resume this request when the config is ready.
>
> **Output standard (mandatory):** every output follows
> [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md):
> the fixed report skeleton (title, TL;DR with a status, facts table, fixed sections, `Next step` or
> `Recommendation` last), plain English, no AI slop, and findings as What / Why it matters / Fix.
> Lint artifacts, report files, and commit messages with `output_lint.py` before writing or sending them.

Standard workflow for evaluating, planning, and applying review feedback on a ticket branch. The
feedback may come from pasted comments, a linter summary, `sdlc-pr-review`, or a GitHub PR
(code host `pr-comments`, see [`code-host.md`](../sdlc-config/references/code-host.md)).

In `{{repo.integration}}` = `direct` mode there are no pull requests: evaluate and apply feedback on
the local ticket branch. Do not open, approve, or merge PRs; landing is done by
`sdlc-ticket-kickoff` Phase 6.

```mermaid
graph TD
    A["Trigger: review feedback"] --> B["Phase 1: Split into points"]
    B --> C["Phase 2: Verify against code, specs, rules, and the OpenSpec change"]
    C --> D["Phase 3: Report"]
    D --> E{"Phase 4: STOP — wait for approval"}
    E -->|Approve| F["Phase 5: Update OpenSpec, fix, verify, commit"]
    E -->|Adjust / reject points| D
```

---

## Core principles

1. **Guilty until proven innocent:** never accept a suggestion blindly. Check it against the real
   code, types, callers, `openspec/specs/`, the project rules, and the ticket's OpenSpec change
   before you agree with it.
2. **The OpenSpec change is the approved plan:**
   - `openspec/changes/<change>/` holds what the user approved at kickoff: scope (`proposal.md`),
     decisions and contracts (`design.md`), behavior (delta `specs/`), and work (`tasks.md`).
   - Feedback that goes against the plan is not a silent ACCEPT. It is either DEFER (out of scope) or
     a decision the user must make (it changes a confirmed decision).
   - When an accepted fix changes the plan, update the plan files first, then the code.
3. **No changes during analysis:** do not edit code, run mutating commands, or commit while analyzing.
   Present the evaluation and plan, then **STOP** and wait for explicit approval.

---

## Verdicts

| Verdict | Meaning | In the plan |
| :--- | :--- | :--- |
| **ACCEPT** | Technically right, a real bug / risk / improvement, fits the project architecture | Included as suggested |
| **REJECT** | Wrong, based on a false assumption, causes a regression, or breaks project rules (`AGENTS.md`, `openspec/specs/`, `{{rules.*}}`) | Excluded, with a concrete technical reason |
| **PARTIAL / DEVIATE** | The concern is valid, but the proposed solution is flawed or breaks conventions | Included with an adapted, correct solution |
| **DEFER / OUT OF SCOPE** | A valid idea, but out of scope for this ticket — including anything `proposal.md` lists as Out of Scope | Excluded now; recommend a follow-up ticket via `sdlc-ticket-create` |

A point that is technically right but **changes a decision confirmed in `design.md`** keeps its
verdict (ACCEPT or PARTIAL) and is marked `Plan change: needs your decision`. Ask the user about it in
the approval block, as a [Decision Brief](../sdlc-config/references/decision-brief.md); never apply it
silently.

---

## Phase 1: Split

1. Split the feedback into numbered points (`Point 1`, `Point 2`, …).
2. For each point, note the files, functions, lines, and the core concern.

## Phase 2: Verify

1. **Load the ticket's OpenSpec change:** `ls -d openspec/changes/*/ | grep -i "<id>-"`. Read
   `proposal.md`, `design.md`, the delta `specs/`, and `tasks.md`. If there is no active change, write
   `OpenSpec Change: N/A — <reason>` in the report and check against `openspec/specs/` only.
2. **Check each point against the plan:**
   - Inside the scope of `proposal.md`? Out of Scope → `DEFER`.
   - Agrees with the decisions and contracts in `design.md`? If it changes one → mark
     `Plan change: needs your decision`.
   - Agrees with the delta spec scenarios? If it would change one, the spec must change too.
3. **Check each point against the code and the rules:**
   - Does the change break a contract or convention in `openspec/specs/`?
   - Does it keep every rule in `{{rules.invariants}}`?
   - Does it keep both sides of each `{{rules.paired_files}}` group in sync?
   - Does it follow `{{i18n.rule}}`, `{{rules.ui}}`, and `{{ui.style_rules}}` where they apply?
4. Give the final verdict.

## Phase 3: Report

```markdown
# Review Feedback Analysis: [<ID>] <Title>

> **TL;DR** — NEEDS YOUR DECISION: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

## Overview
<1–2 sentences: where the review came from, overall assessment, key takeaways.>

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Summary>](<ID-URL>) |
| **Branch** | `<branch>` (<PR [#<pr>](<url>) / no PR>) |
| **OpenSpec Change** | `openspec/changes/<change>/` (or `N/A — <reason>`) |

| # | Topic | File / Area | Verdict | Impact |
|---|---|---|---|---|
| 1 | <summary> | `path/to/file` | `ACCEPT` / `REJECT` / `PARTIAL` / `DEFER` | Low / Medium / High / Critical |

---

## Point by point

### Point 1: <title>
- **Reviewer says:** <what the reviewer asked for>.
- **Code today:** <what the code does, with clickable file links>.
- **Plan says:** <`proposal.md` scope, `design.md` decision, or spec scenario, with a link — or `Not covered by the plan`>.
- **Plan change:** `None` / `Updates <file>` / `Needs your decision — <the decision it changes>`.
- **Assessment:** <why it makes sense or not; trade-offs and risks>.
- **Verdict:** `ACCEPT` | `REJECT` | `PARTIAL / DEVIATE` | `DEFER`
- **Resolution:** <exact planned change, or why no action>.

---

## Implementation plan
*(ACCEPT and PARTIAL points only)*

- [MODIFY] [<file>](<path>)
- [NEW] [<file>](<path>)

1. <step>
2. <step>

## Verification plan
- Verification gate: <commands>.
- Manual checks: <only when behavior visible to a user changes>.

## OpenSpec plan updates
| File | Change |
| :--- | :--- |
| `tasks.md` | `<N>` new tasks (<task numbers>) |
| `design.md` / `specs/` / `proposal.md` | <what changes, or "No change"> |

**Decisions needed** (points marked `Needs your decision`): <one Decision Brief each, or "None">.

---

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

---

## Awaiting your approval
1. **Approve the full plan:** update the OpenSpec change, then apply every accepted point.
2. **Adjust / cherry-pick:** name the points to include, change, or drop.

**Recommendation:** <1 | 2> — <one-sentence reason, for example "all accepted points are low-risk and covered by tests">.
```

## Phase 4: STOP (gate `feedback.apply`)

Do not change files until the user approves the plan or picks points.

**Auto mode** (`../sdlc-config/references/autonomy.md`): apply the ACCEPT and PARTIAL points at once,
create follow-up tickets for DEFER points (gate `ticket.create`), and write
`Auto: feedback.apply → <n> points — <reason>`. Points marked `Plan change: needs your decision` are
critical (`confirmed_decision` / `scope_change`): ask them first, then continue.

## Phase 5: Update OpenSpec, fix, verify, commit

After approval:

1. **Update the OpenSpec change first** (`openspec-update-change`), before any code:
   - `tasks.md`: one `- [ ]` task per accepted point, in its layer, with its verification (for example
     under a `## Review feedback (round <k>)` group).
   - `design.md`: when a point changes a decision, a contract, or a trade-off.
   - Delta `specs/`: when a point changes behavior.
   - `proposal.md`: only when an approved point changes the scope.
2. **Validate:** `openspec validate "<change>" --strict`. Fix format problems yourself and run it again.
   If a fix would change scope or behavior beyond what the user approved, stop and ask.
3. **Apply the changes** layer by layer in `{{layers}}` order, and tick each new task `- [x]` when done.
4. **Verify:** run the verification gate. Confirm `tasks.md` has no open tasks.
5. **Follow-ups:** for every DEFER point, offer a ticket via `sdlc-ticket-create`.
6. **Commit on the ticket branch:** `{{repo.commit_pattern}}` with summary `Address review feedback`
   (one commit per `{{rules.commit_groups}}` group). In `pr` mode, push the branch (it is already
   published) and reply on the PR; in `direct` mode do not push.

```markdown
# Review Feedback Resolved: [<ID>] <Title>

> **TL;DR** — DONE: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Summary>](<ID-URL>) |
| **Fix commits** | `<short-sha>` — `<subject>` |
| **Applied** | `<N>` points (`ACCEPT`: `<A>`, `PARTIAL`: `<P>`) |
| **Rejected / Deferred** | `REJECT`: `<R>`, `DEFER`: `<D>` (follow-up: [<ID>](url) or N/A) |
| **OpenSpec Sync** | `openspec/changes/<change>/`: <files updated>, `<N>` new tasks done, `--strict` PASS |
| **Verification Gate** | <each command: PASS> |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** re-review with `sdlc-pr-review` ("review again"), or land it (`sdlc-ticket-kickoff` Phase 6 / "close it").
```

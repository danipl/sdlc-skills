# Vision: AI executes, you define and you evaluate

This file is the single source of the idea behind sdlc-skills. The README, `AGENTS.md`, and
[`principles.md`](../skills/sdlc-config/references/principles.md) link here instead of repeating it.

## The idea

An AI coding agent is fast at doing work, but it does not know what the work should be. It also
cannot judge by itself whether the result is right for the people who will use it. So the work has
three parts, and each part has one owner:

| Part | Owner | What happens |
| :--- | :--- | :--- |
| **Define** | You | The question gets clear: the idea, the decisions, the ticket, the plan |
| **Execute** | The AI | The work gets done: code, tests, specs, and reports, following the plan |
| **Evaluate** | You | The result gets checked: a hands-on test, a review, the release |

The skills do much of the typing in Define and Evaluate too: they ask questions, draft tickets,
write plans, and run checks. But in those parts the decisions are yours. In Execute, the agent
decides the small things on its own and tells you what it decided.

## The three parts

### Define

The agent cannot guess what you want, so you decide it before any code exists. `sdlc-grill` asks
one question at a time until every decision is made or deferred. `sdlc-ticket-create` writes those
decisions into a ticket. `sdlc-ticket-kickoff` turns the ticket into a plan (an OpenSpec change:
proposal, specs, design, and tasks) and stops until you approve it.

Why you own it: a wrong question answered well is still wrong. Fixing a plan costs minutes. Fixing
code that solves the wrong problem costs days.

### Execute

After you approve the plan, the agent works without stopping: it writes the code and the tests,
runs the checks, and ticks each task. It makes the small choices itself (a helper name, a reused
component) and records them in the plan, so you can read them later.

Why the AI owns it: this is the part where speed matters most and your judgment matters least,
because the plan already holds your decisions.

### Evaluate

You check the result before it reaches users. `sdlc-manual-test` guides you through a hands-on
test. `sdlc-pr-review` checks the code against the plan and the project rules. `sdlc-pr-triage`
says whether a person must look at the PR, and what to look at. `sdlc-release` publishes only after
your yes.

Why you own it: only a person can say that the result is what users need. Checks catch broken
rules; they do not catch a feature that nobody wanted.

## Gates and critical decisions

A **gate** is a point where a skill stops and asks you: approve the plan, land the branch, create
a ticket, publish a release. Gates are how you keep control of Define and Evaluate.

**Auto mode** lets the agent pass routine gates with its own recommendation, so you are not asked
the same easy question ten times. It writes every choice it made in the final report.

A **critical decision** always stops, even in auto mode: a change to scope, security, data loss, a
breaking change, a release, a change to a decision you already confirmed, or anything without a
clear recommendation. These are the decisions that belong to you in every case.

Every report ends with a Decisions table: what you decided, what the agent decided, and what is
still open. So you never lose track of a decision that matters.

## Which skill serves which part

| Skill | Part | Guards (gate ids) |
| :--- | :--- | :--- |
| `sdlc-config` | Define | `config.write` |
| `sdlc-grill` | Define | `decision` |
| `sdlc-ticket-create` | Define | `ticket.create` |
| `sdlc-ticket-research` | Define | `research` |
| `sdlc-ticket-audit` | Define | `ticket.update`, `research` |
| `sdlc-ticket-kickoff` | Define, Execute | `research`, `decision`, `plan.approve`, `design.blast_radius`, `land` |
| `sdlc-epic-delivery` | Define, Execute | `research`, `decision`, `plan.approve`, `land` |
| `wild-frontend-designer` | Execute, Evaluate | `ticket.create`, `land` |
| `sdlc-manual-test` | Evaluate | `manual_test`, `ticket.create`, `ticket.update` |
| `sdlc-pr-review` | Evaluate | `review.post`, `land` |
| `sdlc-pr-feedback` | Evaluate | `feedback.apply` |
| `sdlc-pr-triage` | Evaluate | `review.post`, `triage.merge` |
| `sdlc-release` | Evaluate | `release.publish` |

The gate ids are defined in
[`autonomy.md`](../skills/sdlc-config/references/autonomy.md).

## An example run

1. **Define.** You say "grill this: players can start a short game". The agent asks 6 questions.
   You confirm that only the host can start it. `sdlc-ticket-create` writes the ticket with that
   decision in its Decisions table.
2. **Define.** You say "let's do the ticket". Kickoff writes the plan and shows it. You read the
   design and say "Proceed". This is the gate between Define and Execute.
3. **Execute.** The agent writes the code and the tests, runs the checks, and records two small
   choices in `design.md`.
4. **Evaluate.** `sdlc-manual-test` guides you through 3 checks; you answer "pass" to each.
   `sdlc-pr-review` finds no blocker. Triage says the PR changes a permission rule, so a person
   must review it. You review it and merge. This is the gate between Execute and the users.

## What this is not

- **Not "the agent does everything".** The agent never decides what to build, and never decides
  that the result is good enough for users.
- **Not vibe coding.** No code is written before a plan exists, and no plan exists before the
  question is clear.
- **Not a replacement for your judgment.** Checks and triage tell you where to look. They do not
  look for you.

# Principles — Define, Execute, Evaluate

Step 0 loads this file for every sdlc skill. It holds the rules that come from the vision of
sdlc-skills. The reasons behind them are in the project's
[vision document](https://github.com/danipl/sdlc-skills/blob/main/docs/VISION.md).

## The three parts

| Part | Owner | What happens |
| :--- | :--- | :--- |
| **Define** | The user | The question gets clear: idea, decisions, ticket, plan |
| **Execute** | The agent | The work gets done: code, tests, specs, reports, following the approved plan |
| **Evaluate** | The user | The result gets checked: manual test, review, release |

Each `SKILL.md` names its part and the gates it guards in its `Part:` line, right under its title.

## Rules for the agent

1. **The user owns Define.** Do not decide what to build. When the ticket, the plan, the code, and
   the config do not answer a question that changes behavior or scope, ask it with a
   [Decision Brief](decision-brief.md).
2. **The user owns Evaluate.** Never say a result is good enough for users. Say what you ran and what
   it printed; a person decides whether it is right.
3. **The agent owns Execute, inside the approved plan.** Make the small choices yourself (a name, a
   reused helper) and record each one, in `design.md` Decisions or in the report.
4. **Never take a critical decision.** A decision in a category of
   [`autonomy.md`](autonomy.md) section 3 stops and asks, also in auto mode.
5. **Every gate is a human control point.** Do not remove, skip, or weaken a gate to finish faster.
   Auto mode passes only routine gates, and records each one.
6. **Every report shows the decisions.** Its `## Decisions` section lists what the user decided, what
   the agent decided, and what is still open ([`output-standard.md`](output-standard.md) section 2).

# Design: [SK-98] Fix five live test scenarios that do not pass on GitHub

## Context

`run_command` in `test/evals/provider_agent.py` passes its whole environment to every command. On GitHub that includes `GITHUB_WORKSPACE`, which points to the real checkout, and `AI_PROVIDER_API_KEY`. One report described the real checkout. The run kept no list of commands, so the exact path to it is not known.

## Layer-by-Layer Plan

1. **SKILL:** state the ready-or-draft stop in `sdlc-epic-delivery`, the lowercase id in `sdlc-ticket-kickoff`, and the first line of a reply in `output-standard.md` and `review-report.md`.
2. **TEST:** correct two scenarios, add `command_env()` to `provider_agent.py`, and add a unit test.

The other layers do not change. No gate becomes weaker, and no paired file is touched.

## Design Review
N/A — rule wording, test data, and one helper in the test agent change; no public interface changes.

## Decisions

1. **(auto) Remove the variables in `provider_agent.py`.** Alternative: `run_evals.py`. Rejected, because the agent process itself needs the provider key.
2. **(auto) Set `plan.approve: ask` in the stacked epic scenario.** Alternative: let the agent build everything and check the final report. Rejected, because the scenario checks the proposal, and a full build needs more than 40 turns.
3. **(auto) Keep the checks of the other three scenarios.** They found real misses.
4. **(auto) Raise the time limit of two scenarios to 300 seconds.** The stacked epic timed out in 2 of 3 local runs at 180 seconds, and the kickoff needed up to 171 seconds.
5. **Write each agent step to `stderr` as it happens.** The user asked for it, because one scenario timed out on GitHub and left no record. Alternative: a higher limit. Rejected, because it can hide a stuck agent.

## Risks / Trade-offs

- **The agent can still search the disk for the checkout** → a container would prevent it; that is out of scope.
- **Model output varies** → run each scenario several times and report the counts.

## Open Questions

None.

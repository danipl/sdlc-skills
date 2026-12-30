# Proposal: [SK-98] Fix five live test scenarios that do not pass on GitHub

## Why

A full live run on GitHub had 5 of 19 results that did not pass ([SK-98](https://github.com/danipl/sdlc-skills/issues/98)). Two scenarios cannot pass when the skill follows its rules. In the other three, the agent missed a rule of the skill.

## What Changes

- Two scenarios get a setup that matches what they check.
- Three existing rules are stated at the step where they apply.
- The `provider` agent runs its commands without the CI variables and without the provider key.

## Out of Scope

- Weaker checks in the three scenarios where the agent missed a rule.
- The `claude` command of the runner (SK-96) and the auto mode question (SK-94).
- A full sandbox for the agent, such as a container.

## Drift

None. `origin/main` at `aadab95` has the scenarios and rules that the failed run used.

## Capabilities

`skip_specs: true` — the rules stay the same. Only their wording and the test tooling change.

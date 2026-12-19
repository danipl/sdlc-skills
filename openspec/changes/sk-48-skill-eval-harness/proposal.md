# Proposal

`skip_specs: true` — internal opt-in test tooling under `test/evals/`; runtime skill behavior and the published npm package do not change.

## Why

Ticket: [SK-48](https://github.com/danipl/sdlc-skills/issues/48). Static checks (`test/check_skills.py`), script unit tests (`test/python/`), and installer tests (`test/cli.test.js`) do not run skills end-to-end with an AI agent. A `SKILL.md` edit can pass every static check and still cause an agent to skip a gate, ignore `.agents/sdlc.yaml`, or write a malformed report.

## What Changes

- Add `test/evals/output/` to `.gitignore` so generated transcripts, logs, and artifacts stay out of git.
- Add `test/evals/run_evals.py`, an opt-in Python runner (standard library only) that:
  - Copies a scenario's fixture into a fresh temporary git repository without touching the main working tree.
  - Runs a configured agent CLI command template (presets for `claude` and `codex`, or custom `--cmd`) with a per-scenario timeout.
  - Reports clear errors and exits non-zero when the CLI is missing, times out, or returns non-zero.
  - Writes raw transcripts, command logs, metadata, and generated artifacts under `test/evals/output/`.
  - Runs deterministic assertions (`output_lint.py`, git status cleanliness, file existence, substring/regex checks).
- Add two initial smoke scenarios under `test/evals/scenarios/` and minimal project-agnostic fixtures under `test/evals/fixtures/`:
  - `config-gate-missing`: runs a kickoff prompt in a repo without `.agents/sdlc.yaml` and checks that the agent stops and leaves the repo clean.
  - `ticket-kickoff-report-lint`: checks that a generated report passes `skills/sdlc-config/scripts/output_lint.py --kind report` in a repo with `tracker.type: none`.
- Add `test/evals/README.md` documenting usage, presets, scenario schema, and output layout.
- Add `test/python/test_evals.py` testing the runner with a stub agent command (execution, assertions, timeout, temp-dir cleanup, missing CLI error, and `git check-ignore` on `test/evals/output/`).

## Out of Scope

- Running live LLM evals on every pull request in `.github/workflows/checks.yml`.
- LLM-as-a-judge scoring or external eval SaaS dependencies.
- Modifying existing skills or weakening approval gates.
- Changing `AGENTS.md`, `.agents/sdlc.yaml`, `README.md` `## Skills`, `skills/sdlc-config/SKILL.md` `## Skill family`, or `package.json`.

## Capabilities

### New Capabilities
None (`skip_specs: true`).

### Modified Capabilities
None (`skip_specs: true`).

## Impact

- `.gitignore`: ignores `test/evals/output/`.
- `test/evals/`: new opt-in eval harness, fixtures, smoke scenarios, and README.
- `test/python/test_evals.py`: new unit tests executed by `python3 -m unittest discover -s test/python`.
- No changes to `skills/`, `cli/`, `packaging/`, `.github/workflows/`, `package.json`, `AGENTS.md`, or `.agents/sdlc.yaml`.

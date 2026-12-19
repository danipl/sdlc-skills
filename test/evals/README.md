# Skill Eval Harness

Opt-in local runner that executes end-to-end scenarios in isolated temporary git repositories and checks deterministic assertions. Live agent runs are not part of CI.

## Usage

List available scenarios:

```bash
python3 -I test/evals/run_evals.py --list
```

Run all scenarios with a built-in CLI preset (`claude` or `codex`):

```bash
python3 -I test/evals/run_evals.py --backend claude
python3 -I test/evals/run_evals.py --backend codex
```

Run one scenario with a custom command template (no shell interpolation):

```bash
python3 -I test/evals/run_evals.py --scenario config-gate-missing --cmd "my-agent --prompt-file {prompt_file}"
```

Available template placeholders:

- `{prompt}`: full prompt text
- `{prompt_file}`: path to a file inside the temp workspace containing the prompt
- `{cwd}`: absolute path to the temporary fixture git repository

## Outputs

Every run writes transcripts, logs, and assertion results to `test/evals/output/<run-id>/`:

- `summary.json`: run metadata and pass/fail counts
- `<scenario-id>/stdout.txt`: captured stdout transcript
- `<scenario-id>/stderr.txt`: captured stderr log
- `<scenario-id>/result.json`: exit code, duration, command, error, and per-assertion results

`test/evals/output/` is ignored in `.gitignore`.

## Scenario Format

Each JSON file under `test/evals/scenarios/` defines:

- `id`: unique scenario slug
- `description`: short summary shown by `--list`
- `fixture`: directory name under `test/evals/fixtures/`
- `prompt`: prompt sent to the agent CLI
- `timeout_seconds`: maximum runtime before the runner terminates the process
- `assertions`: list of deterministic checks:
  - `{"type": "git_clean"}`: verifies `git status --porcelain` is empty
  - `{"type": "file_exists", "path": "relative/path"}`: verifies a file exists in the workspace
  - `{"type": "contains", "value": "text", "case_sensitive": false}`: checks substring match in stdout
  - `{"type": "regex", "pattern": "...", "case_sensitive": false}`: checks regex match in stdout
  - `{"type": "output_lint", "kind": "report|artifact|commit|pr", "file": "optional/rel/path"}`: runs `skills/sdlc-config/scripts/output_lint.py`

## Try Skills Interactively (Dummy Sandbox)

To feel how this branch's real skills behave before publishing a release, spin up the `dummy-app` fixture (`test/evals/fixtures/dummy-app/`, a zero-dependency Node.js TODO CLI) with this checkout's `skills/` installed locally:

```bash
python3 -I test/evals/setup_sandbox.py --agent claude
```

This creates a fresh git repo under `test/evals/output/sandbox-dummy-app-<timestamp>/` (gitignored), commits the baseline, and runs `node cli/sdlc-skills.js install --agent claude --project`. Open your agent inside that folder and run skills normally (for example `/sdlc-grill add a search command` or `/sdlc-ticket-kickoff`).

A repo-only skill (`test/evals/skill/SKILL.md`, not published to npm) wraps this workflow. To enable it locally in this repo:

```bash
ln -s "$(pwd)/test/evals/skill" .agents/skills/try-sdlc-skills
```

## Tests

Deterministic unit tests run in CI with a stub command (no live agent CLI required):

```bash
python3 -m unittest test/python/test_evals.py
```

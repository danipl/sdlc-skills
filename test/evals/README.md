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

## Tests

Deterministic unit tests run in CI with a stub command (no live agent CLI required):

```bash
python3 -m unittest test/python/test_evals.py
```

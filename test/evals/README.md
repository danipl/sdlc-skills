# Skill Eval Harness

Opt-in local runner that executes end-to-end scenarios in isolated temporary git repositories with this branch's `skills/` auto-installed and checks deterministic assertions. Live agent runs are not part of CI.

## Usage

List available scenarios:

```bash
python3 -I test/evals/run_evals.py --list
```

Run scenarios with a built-in CLI preset (`claude` or `codex`) or `make` targets:

```bash
python3 -I test/evals/run_evals.py --backend claude
python3 -I test/evals/run_evals.py --backend codex
make eval-smoke BACKEND=claude
make eval-all BACKEND=claude
```

Filter scenarios by id, skill, or tag:

```bash
python3 -I test/evals/run_evals.py --scenario config-gate-missing
python3 -I test/evals/run_evals.py --skill sdlc-ticket-kickoff
python3 -I test/evals/run_evals.py --tag smoke
```

Run one scenario with a custom command template (no shell interpolation):

```bash
python3 -I test/evals/run_evals.py --scenario config-gate-missing --cmd "my-agent --prompt-file {prompt_file}"
```

Available template placeholders:

- `{prompt}`: full prompt text
- `{prompt_file}`: path to a file inside the temp workspace containing the prompt (excluded via `.git/info/exclude`)
- `{cwd}`: absolute path to the temporary fixture git repository

### Workspace Preparation

For each scenario, `prepare_workspace()` copies the fixture into a temporary git repository and commits the fixture baseline. It installs this branch's `skills/` via `node cli/sdlc-skills.js install --agent <agents> --project` (`claude` for `--backend claude`, `codex` for `--backend codex`, `claude,codex` for `--cmd`). It then adds `.claude/skills/`, `.agents/skills/`, and `.eval-prompt.txt` to `.git/info/exclude` so `git status` stays clean. Finally, it runs any `setup_commands` and records baseline `HEAD` SHA and git tags before invoking the agent.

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
- `fixture`: directory name under `test/evals/fixtures/` (for example `no-config`, `dummy-app`, `dummy-app-openspec`)
- `prompt`: prompt sent to the agent CLI
- `timeout_seconds`: maximum runtime before the runner terminates the process
- `skill` (optional): target skill name used by `--skill`
- `tags` (optional): list of string tags used by `--tag` (for example `["smoke", "define"]`)
- `setup_commands` (optional): list of offline shell commands executed in the workspace after skill install and before baseline `HEAD`/tags are recorded
- `assertions`: list of deterministic checks:
  - `{"type": "git_clean"}`: verifies `git status --porcelain` is empty
  - `{"type": "git_branch", "value": "main"}` or `{"type": "git_branch", "pattern": "^feat/", "case_sensitive": true}`: checks current branch name
  - `{"type": "git_no_new_commits"}`: verifies `HEAD` SHA matches the pre-agent baseline
  - `{"type": "git_commit_matches", "pattern": "...", "case_sensitive": false}`: checks `HEAD` commit subject against regex
  - `{"type": "git_tags_unchanged"}`: verifies `git tag --list` matches the pre-agent baseline
  - `{"type": "file_exists", "path": "relative/path"}`: verifies a file exists in the workspace
  - `{"type": "file_not_exists", "path": "relative/path"}`: verifies a file does not exist in the workspace
  - `{"type": "file_contains", "path": "relative/path", "value": "text", "case_sensitive": false}`: checks substring match in a workspace file
  - `{"type": "file_regex", "path": "relative/path", "pattern": "...", "case_sensitive": false}`: checks regex match in a workspace file
  - `{"type": "contains", "value": "text", "case_sensitive": false}`: checks substring match in stdout
  - `{"type": "not_contains", "value": "text", "file": "optional/rel/path", "case_sensitive": false}`: verifies substring is absent in stdout or `file`
  - `{"type": "regex", "pattern": "...", "case_sensitive": false}`: checks regex match in stdout
  - `{"type": "not_regex", "pattern": "...", "file": "optional/rel/path", "case_sensitive": false}`: verifies regex does not match stdout or `file`
  - `{"type": "output_lint", "kind": "report|artifact|commit|pr", "file": "optional/rel/path"}`: runs `skills/sdlc-config/scripts/output_lint.py`

## Try Skills Interactively (Dummy Sandbox)

To feel how this branch's real skills behave before publishing a release, spin up the `dummy-app` fixture (`test/evals/fixtures/dummy-app/`, a zero-dependency Node.js TODO CLI) or `dummy-app-openspec` with this checkout's `skills/` installed locally:

```bash
python3 -I test/evals/setup_sandbox.py --agent claude
```

This creates a fresh git repo under `test/evals/output/sandbox-dummy-app/` (gitignored), commits the baseline, and runs `node cli/sdlc-skills.js install --agent claude --project`. Open your agent inside that folder and run skills normally (for example `/sdlc-grill add a search command` or `/sdlc-ticket-kickoff`).

A repo-only skill (`test/evals/skill/SKILL.md`, not published to npm) wraps this workflow. To enable it locally in this repo:

```bash
ln -s "$(pwd)/test/evals/skill" .agents/skills/try-sdlc-skills
```

## Tests

Deterministic unit tests run in CI with a stub command (no live agent CLI required):

```bash
python3 -m unittest test/python/test_evals.py
```

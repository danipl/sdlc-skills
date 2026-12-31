# Skill Eval Harness

Opt-in local runner that executes end-to-end scenarios in isolated temporary git repositories with this branch's `skills/` auto-installed and checks deterministic assertions. Live agent runs are not part of CI.

## Usage

List available scenarios:

```bash
python3 -I test/evals/run_evals.py --list
```

Run scenarios with a built-in CLI preset (`claude`, `codex`, or `provider`) or `make` targets:

```bash
python3 -I test/evals/run_evals.py --backend claude
python3 -I test/evals/run_evals.py --backend codex
python3 -I test/evals/run_evals.py --backend provider --tag smoke
make eval-smoke BACKEND=claude
make eval-all BACKEND=claude
```

Filter scenarios by id, skill, or tag:

```bash
python3 -I test/evals/run_evals.py --scenario config-gate-missing
python3 -I test/evals/run_evals.py --skill sdlc-ticket-kickoff
python3 -I test/evals/run_evals.py --skill "sdlc-ticket-kickoff, sdlc-pr-review"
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

### Auto Mode in Prompts

A skill that needs approval asks for auto mode first when the prompt has no signal. Start a scenario prompt with `Auto mode off.` (or `Auto-mode.`) unless the scenario tests that question. The runner removes `CI` from the agent environment, because a CI run never asks.

### Claude Backend

`--backend claude` runs `claude -p` with `--setting-sources project,local`. Claude Code gives a skill in `~/.claude/skills` priority over the copy in the workspace, so with your user settings the run would test your installed skills and not this branch. Your own permission settings are not loaded either, so the preset allows only the tools in `CLAUDE_ALLOWED_TOOLS` (`run_evals.py`). When a new scenario needs another command, add it there. A custom `--cmd` does not get these flags: add them yourself.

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

## Generic AI Provider Backend and Manual GitHub Actions Workflow

`--backend provider` runs `test/evals/provider_agent.py` (stdlib-only) against any OpenAI-compatible `/chat/completions` endpoint using three environment variables:

- `AI_PROVIDER_API_KEY` (required; never printed or written to outputs)
- `AI_PROVIDER_URL` (OpenAI-compatible base URL)
- `AI_PROVIDER_MODEL` (model identifier)

Example local run with OpenRouter:

```bash
export AI_PROVIDER_API_KEY="sk-or-..."
export AI_PROVIDER_URL="https://openrouter.ai/api/v1"
export AI_PROVIDER_MODEL="deepseek/deepseek-v4.1-flash-1214"
python3 -I test/evals/run_evals.py --backend provider --tag smoke
```

### Manual GitHub Actions Workflow and PR Comments

`.github/workflows/evals.yml` never runs automatically on pull requests or pushes (`.github/workflows/checks.yml` stays LLM-free). You can trigger it in two ways:

1. Create a GitHub Actions environment named `evals` in repository settings.
2. Add `AI_PROVIDER_API_KEY` as an environment secret, and `AI_PROVIDER_URL` and `AI_PROVIDER_MODEL` as environment variables (or secrets).
3. **From the Actions tab:** open **Actions -> evals -> Run workflow** and choose optional `skill`, `tag` (default `smoke`, or `all`), `model`, and `timeout` inputs.
4. **From any pull request (repo owner and repository admins only):** comment `/evals` (runs `smoke`), `/evals define`, `/evals execute`, `/evals evaluate`, `/evals all`, `/evals skill:<name>`, or `/evals skill:<name1>, <name2>, <name3>`. A secret-free `authorize` job checks `permission == "admin"` before `live-evals` loads `environment: evals` secrets, then posts the pass/fail table (with the `/evals skill:<name>` re-run command for each scenario) back to the PR.
5. Download the `eval-outputs-<run-id>` artifact to inspect `summary.json`, `stdout.txt`, `stderr.txt`, and `result.json` (uploaded even on failure).

## Tests

Deterministic unit tests run in CI with a stub command (no live agent CLI required):

```bash
python3 -m unittest test/python/test_evals.py
```

# Proposal

**Ticket:** [SK-61](https://github.com/danipl/sdlc-skills/issues/61) — E1.6 INFRA: Add generic AI provider backend and manual-only GitHub Actions eval workflow
`skip_specs: true` — internal eval runner backend and manual-only CI workflow under `test/evals/` and `.github/workflows/`; runtime skill behavior does not change.

## Why

Running live LLM evals currently requires invoking a local coding agent (`claude` or `codex`) manually on a developer's machine. Maintainers need a way to run the exact same eval scripts either locally or on demand from GitHub Actions (manual trigger only, never on pull requests) using any OpenAI-compatible AI provider configured through generic environment variables (`AI_PROVIDER_API_KEY`, `AI_PROVIDER_URL`, `AI_PROVIDER_MODEL`).

## What Changes

### In Scope
- Add a stdlib-only OpenAI-compatible tool-calling agent script (`test/evals/provider_agent.py`) that reads `AI_PROVIDER_API_KEY`, `AI_PROVIDER_URL`, and `AI_PROVIDER_MODEL` (never logging or printing `AI_PROVIDER_API_KEY`), loads installed workspace skills, and supports file read/write and shell command tools.
- Add `--backend provider` to `test/evals/run_evals.py` that validates `AI_PROVIDER_API_KEY`, `AI_PROVIDER_URL`, and `AI_PROVIDER_MODEL` upfront (failing fast with a clear error if unset) and invokes `provider_agent.py` without hardcoding any vendor URL or model.
- Add `.github/workflows/evals.yml`:
  - Triggered only by `workflow_dispatch` (never `push` or `pull_request`).
  - Inputs: `skill` (optional), `tag` (optional, default `smoke`), `model` (optional override for `AI_PROVIDER_MODEL`), `timeout` (optional).
  - Uses `environment: evals` with `AI_PROVIDER_API_KEY` secret and `AI_PROVIDER_URL` / `AI_PROVIDER_MODEL` vars/secrets.
  - Runs `python3 -I test/evals/run_evals.py --backend provider` with the provided inputs.
  - Uploads `test/evals/output/` as a downloadable artifact via `if: always()`.
- Document local and GitHub Actions setup (including an OpenRouter example) in `test/evals/README.md` (linted with `output_lint.py --kind artifact --template`).
- Add offline unit tests in `test/python/test_evals.py` for missing env var errors, command resolution, secret redaction, and `provider_agent.py` tool execution without network calls.

### Out of Scope
- Adding live LLM runs to `.github/workflows/checks.yml` or any PR/push trigger.
- Hardcoding OpenRouter or any specific vendor URL or model inside `run_evals.py` or `provider_agent.py`.
- Adding third-party Python dependencies.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layer `TEST` and `INFRA`: adds `test/evals/provider_agent.py` and `.github/workflows/evals.yml`; updates `test/evals/run_evals.py`, `test/evals/README.md`, and `test/python/test_evals.py`.
- `.github/workflows/checks.yml` remains completely untouched and LLM-free.

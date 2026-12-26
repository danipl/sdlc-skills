# Tasks

## 1. TEST — Generic OpenAI-compatible provider backend

- [ ] 1.1 Create `test/evals/provider_agent.py` (stdlib-only) implementing an OpenAI-compatible `/chat/completions` tool loop (`read_file`, `write_file`, `run_command`) driven by `AI_PROVIDER_API_KEY`, `AI_PROVIDER_URL`, and `AI_PROVIDER_MODEL` with max-turn cap and zero secret logging.
- [ ] 1.2 Add `"provider"` preset and `validate_provider_env()` to `test/evals/run_evals.py`.

## 2. INFRA & DOCS — Manual workflow, README, and unit tests

- [ ] 2.1 Create `.github/workflows/evals.yml` with `on: workflow_dispatch` only, `environment: evals`, inputs (`skill`, `tag` default `smoke`, `model`, `timeout`), `python3 -I test/evals/run_evals.py --backend provider`, and `if: always()` upload of `test/evals/output/`.
- [ ] 2.2 Document local and GitHub Actions setup (with an OpenRouter example) in `test/evals/README.md`, and add offline unit tests in `test/python/test_evals.py` covering missing env vars, command resolution, `provider_agent.py` tool calls, and secret non-leakage.
- [ ] 2.3 Run the full verification gate (`output_lint.py --kind artifact --template test/evals/README.md`, `python3 -I test/check_skills.py`, `python3 -m unittest discover -s test/python`, `npm test`) and verify `.github/workflows/checks.yml` is untouched.

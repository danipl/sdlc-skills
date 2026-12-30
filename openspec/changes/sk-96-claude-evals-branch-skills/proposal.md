# Proposal: [SK-96] Make Claude live tests use the branch's own skills

## Why

With the same skills in `~/.claude/skills`, `run_evals.py --backend claude` tests those copies and not the branch ([SK-96](https://github.com/danipl/sdlc-skills/issues/96)). The result then says nothing about the change under test.

## What Changes

- The `claude` preset loads only project and local settings, so personal skills are not loaded.
- The preset allows a short list of tools, because the personal permission settings are not loaded either.

## Out of Scope

- The `codex` and `provider` backends, and custom `--cmd` commands.
- The developer's own files under `~/.claude`.

## Drift

None. `origin/main` at `aadab95` has the plain `claude -p` preset.

## Capabilities

`skip_specs: true` — test tooling only. No skill changes its behavior.

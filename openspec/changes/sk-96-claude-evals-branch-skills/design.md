# Design: [SK-96] Make Claude live tests use the branch's own skills

## Context

`prepare_workspace()` installs the branch's skills in the temporary repository. Claude Code gives a personal skill priority over a project skill with the same name, so the installed copy wins.

## Layer-by-Layer Plan

1. **TEST:** change `PRESET_COMMANDS["claude"]` in `test/evals/run_evals.py`, and update `test/python/test_evals.py`.
2. **DOCS:** explain the preset in `test/evals/README.md`.

The other layers do not change. No project invariant or paired file is touched.

## Design Review
N/A — one command preset in the test runner changes; no interface or code path changes.

## Decisions

1. **(auto) Use `--setting-sources project,local`.** Alternative: a separate `CLAUDE_CONFIG_DIR`. Rejected, because it can also hide the developer's sign-in.
2. **(auto) Use a short `--allowedTools` list.** Alternative: skip all permission checks. Rejected, because the agent runs on the developer's computer.

## Risks / Trade-offs

- **A new scenario needs another tool** → the agent reports the blocked command in `stdout.txt`; add the tool to the list.

## Open Questions

None.

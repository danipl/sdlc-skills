---
name: try-sdlc-skills
description: "Repo-only helper skill (NOT part of the published sdlc-skills package). Creates a disposable dummy-app git sandbox with this repository's local skills/ installed so a maintainer can test real skill behavior interactively before releasing."
user-invocable: true
---

# Try SDLC Skills (Repo-Only)

This skill lives under `test/evals/skill/` so it is **never** shipped in the npm package (`package.json` publishes only `cli/` and `skills/`).

To install it locally for your agent in this repository (gitignored):

```bash
ln -s "$(pwd)/test/evals/skill" .agents/skills/try-sdlc-skills
# or for Claude Code:
ln -s "$(pwd)/test/evals/skill" .claude/skills/try-sdlc-skills
```

## Workflow

1. Ask which agent to test (`claude`, `codex`, `antigravity`, `opencode`, `pi`, `qwen`, or `kilocode`) if the user did not say.
2. Run the sandbox setup script from the repository root:
   ```bash
   python3 -I test/evals/setup_sandbox.py --agent <agent>
   ```
   This copies `test/evals/fixtures/dummy-app/` into a fresh git repository under `test/evals/output/` (gitignored) and installs this checkout's `skills/` using `node cli/sdlc-skills.js install --agent <agent> --project`.
3. Run `npm test` inside the new sandbox folder to confirm the baseline passes.
4. Report the exact sandbox path, the command to open a normal session there, 2–3 sample prompts from `dummy-app/README.md`, and the `rm -rf <path>` cleanup command.

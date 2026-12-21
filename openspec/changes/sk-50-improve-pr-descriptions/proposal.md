# Proposal

## Why

Current PR descriptions written for [SK-50](https://github.com/danipl/sdlc-skills/issues/50) do not give human or AI reviewers enough context to understand a delivery on their own. They lack a top-level summary, do not explain how the change works, omit the pre-implementation Design Review and blast radius highlights, and leak workflow noise such as OpenSpec links or internal skill names.

## What Changes

- **BREAKING**: Replace the default PR body layout in `skills/sdlc-config/references/integration.md` and `skills/sdlc-config/references/output-standard.md` with 6 sections: `## Summary`, `## Why`, `## How`, `## Design analysis`, `## Non-functional impact`, and `## How to review & test`.
- Keep only `Ticket: [<ID>](<ID-URL>)` and `Closes #<n>` (when configured) in the PR footer, and ban `sdlc-*` skill names, internal script names, and `OpenSpec` links or prose mentions from PR descriptions.
- **BREAKING**: Update `skills/sdlc-config/scripts/output_lint.py --kind pr` to require non-empty `Summary`, `Why`, `How`, `Design analysis`, and `Non-functional impact` headings (level 2 to 4, case ignored) as `ERROR`, with no legacy alias for `What changes`.
- Add a non-blocking `WARN` check in `output_lint.py --kind pr` when prose outside code blocks mentions `sdlc-*` skill names or `OpenSpec`, respecting `communication.allow` in `.agents/sdlc.yaml`.
- Rewrite `skills/sdlc-config/references/pr-body-example.md` with a realistic example (including a Mermaid code-path flow, an interface diff block, and a blast radius table) that passes `output_lint.py --kind pr`.
- Update `test/python/test_output_lint.py` and the `pr-description` specification.

### Out of Scope

- Pulling `sdlc-ticket-research` (Context Brief) content into PR descriptions.
- Adding LLM eval scenarios under `sk-48-skill-eval-harness` for PR body generation.
- Maintaining a temporary compatibility alias for `## What changes` in `output_lint.py --kind pr`.

### Drift Reconciliation

None — the current code in `integration.md`, `output-standard.md`, `pr-body-example.md`, `output_lint.py`, `test_output_lint.py`, and `openspec/specs/pr-description/spec.md` matches the assumptions in SK-50.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `pr-description`: Update the default PR body structure to the 6-section layout (including Design Review and blast radius summary), ban process-noise mentions in PR descriptions, and update `output_lint.py --kind pr` to require the 5 new sections and warn on `sdlc-*` / `OpenSpec` prose mentions.

## Impact

- Affected layers: `SKILL` (`skills/sdlc-config/references/`), `SCRIPT` (`skills/sdlc-config/scripts/output_lint.py`), `TEST` (`test/python/test_output_lint.py`), and `DOCS` (`openspec/specs/pr-description/spec.md`).
- Breaking CLI contract change for `output_lint.py --kind pr`: downstream projects using custom `repo.pr_template` or older PR bodies with `## What changes` will fail `--kind pr` until they adopt the 5 required headings (`Summary`, `Why`, `How`, `Design analysis`, `Non-functional impact`).
- Landed as a breaking Conventional Commit (`feat(SK-50)!: ...`) so Release Please documents the template change.

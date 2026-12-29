# Proposal: [SK-87] Update auto-mode rules for PR and manual-test checkpoints

## Why

Auto mode currently stops for routine ready/draft and manual-test answer questions, adding unnecessary developer turns and conflicting with automatic epic delivery. SK-87 lets auto mode use the existing recommendation logic for those routine checkpoints while preserving critical stops, manual mode, and honest manual-test evidence.

## What Changes

- Update `AGENTS.md` and `.agents/sdlc.yaml` with the explicitly approved auto-mode exception. Keep `autonomy.auto_mode: false`, Step 0, approval gates, and every critical category unchanged.
- Update `skills/sdlc-config/references/autonomy.md`, `integration-pr.md`, `integration-direct.md`, and related configuration references so auto mode skips only the ready/draft question and the final manual-test yes/no questions. Reuse existing recommendations; keep the stop when no clear recommendation exists.
- Update `skills/sdlc-manual-test/`, `skills/sdlc-ticket-kickoff/`, `skills/sdlc-epic-delivery/`, `skills/wild-frontend-designer/`, and `skills/sdlc-pr-review/` references. Per-check developer answers (`done`, `pass`, `bug`, `improvement`, `help`) remain required; auto mode must never invent a pass result.
- Add the new `autonomy` capability spec. Update the active SK-82 delta `openspec/changes/sk-82-epic-delivery-at-once/specs/epic-delivery/spec.md` and its ready/draft eval scenario together with SK-87, preserving all other SK-82 behavior.
- Add focused tests and eval scenarios for automatic skips, manual-mode questions, explicit `autonomy.gates` `ask` overrides, critical stops, and no-fake-pass behavior. Keep paired catalog files synchronized if summaries change.
- Coordinate with SK-86 report-template changes after SK-86 lands in wave 1; do not revert its shared-file changes.

## Out of Scope

- A global change to `autonomy.auto_mode` or manual-mode checkpoint behavior.
- Ticket or PR body format changes, chat-output changes covered by SK-86, security/data-loss/release/critical-category changes, AR-10, or `armarally`.
- Application code, tracker updates, pushes, or landing in this planning change.

## Drift Reconciliation

The current autonomy, PR, manual-test, and SK-82 delta rules require the two routine stops that SK-87 removes. The active SK-82 delta and eval are updated explicitly approved. SK-86 will change shared report templates; this plan describes the code after SK-86 lands and preserves those report-template changes.

## Capabilities

### New Capabilities

- `autonomy`: auto/manual gate resolution, routine checkpoint skipping, critical stops, explicit `ask` overrides, and automatic-decision recording.

### Modified Capabilities

- None in this change. The explicitly approved companion edit updates the active SK-82 delta directly; there is no living `epic-delivery` spec at `openspec/specs/epic-delivery/`.

## Impact

- Ticket: [SK-87](https://github.com/danipl/sdlc-skills/issues/87), epic SK-85, wave 2 after SK-86.
- Project rules and configuration: `AGENTS.md`, `.agents/sdlc.yaml`.
- Skill contracts and references: `skills/sdlc-config/references/`, `skills/sdlc-manual-test/`, `skills/sdlc-ticket-kickoff/`, `skills/sdlc-epic-delivery/`, `skills/wild-frontend-designer/`, and `skills/sdlc-pr-review/`.
- Specs and tests: new `openspec/specs/autonomy/spec.md` after archive, the active SK-82 delta, focused unit/static checks, and `test/evals/scenarios/`.
- Paired catalog: `README.md` `## Skills` and `skills/sdlc-config/SKILL.md` `## Skill family` when summaries change.

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| Ticket decision 1: auto mode skips only ready/draft and final manual-test yes/no checkpoints; per-check answers and critical stops remain | You | proposal.md, design.md, autonomy delta |
| Ticket decision 2: update rules, skills, specs, and tests together; reuse recommendations and stop when no clear recommendation exists | You | proposal.md, design.md, tasks.md |
| Ticket decision 3: explicit `autonomy.gates` `ask` overrides remain binding and force questions | You | proposal.md, design.md, autonomy delta |
| Ticket decision 4: verification, failure, security, data-loss, release, and other critical stops remain active | You | proposal.md, design.md, tasks.md |
| Ticket decision 5: reuse lint and tests; add focused auto-mode scenarios without inventing pass results | You | proposal.md, design.md, tasks.md |
| Approved SK-82 reconciliation: update its active delta and ready/draft eval together with SK-87 | You | proposal.md, design.md, tasks.md |
| Approved project-rule edits: `AGENTS.md` and `.agents/sdlc.yaml` may change for these confirmed behaviors only | You | proposal.md, design.md, tasks.md |

# Kickoff Phases 1–4: Analyze & Plan

Read before starting Phase 1. Keep all edits inside `openspec/changes/<change>/` (no application code).

## Phase 1: Fetch ticket & research gate

1. Run tracker `read` and `comments` for `<ID>` (accept `#<n>` on GitHub/GitLab). If epic, report it and recommend `sdlc-epic-delivery` or kicking off its first open subtask.
2. **Confirmed decisions:** check for a `## Decisions` table in the ticket (`confirmed_decision`, critical). Follow [`../../sdlc-config/references/ticket-decisions.md`](../../sdlc-config/references/ticket-decisions.md). If absent, note `Confirmed decisions: none listed`.
3. **Research gate** (gate `research`, skip on Phase 0 resume): follow [`../../sdlc-config/references/research-gate.md`](../../sdlc-config/references/research-gate.md) and print its one-line result.

## Phase 2: Branch from fresh default branch

1. Run `git fetch {{repo.remote}} {{repo.default_branch}}` and `git status --porcelain` (warn if dirty).
2. Name branch via `{{repo.branch_pattern}}` (`{type}` from `{{repo.branch_types}}`, lowercase slug). `{id}` is the **lowercase** ticket id (`cd-12`, never `CD-12`); only `{ID}` keeps the capitals.
3. If matching branch exists, `git checkout <branch>`; else `git checkout -b <branch> <BASE>`.
4. Print compact `### Phase 2 — Branch Status` table (`Active branch`, `Base`, `Action`, `Working tree`, `Warning`).

## Phase 3: Code alignment & OpenSpec drift

Start from the Context Brief if one exists (re-check only what changed since its `Base commit`):
1. Extract Problem, Goal, Scope, Out of Scope, DoD, and read linked ADRs (`read-adr` or `{{adr.path}}`).
2. Run `openspec list --specs`; read every touched spec (`openspec show "<id>" --type spec`) and `{{openspec.key_specs}}`.
3. Inspect code (CodeGraph if `.codegraph/` exists, else grep/reads via `{{layers}}`). Check `{{rules.invariants}}`, both sides of `{{rules.paired_files}}`, `{{i18n.rule}}` (if enabled), and `{{rules.ui}}` / `{{ui.style_rules}}` (if UI). Load matching `{{rules.related_skills}}`.
4. Record `### Phase 3 — Alignment & Drift` table (`Prior implementation`, `Drift / divergence`, `Ticket usable as-is`, `Specs loaded`).

## Phase 3.5: Grill open decisions (only if needed, gate `decision`)

Skip if Phase 3 left no user decision (`Grill: skipped — no open decisions`). Otherwise load [`sdlc-grill`](../../sdlc-grill/SKILL.md) for open branches only, one question at a time with a Decision Brief ([`../../sdlc-config/references/decision-brief.md`](../../sdlc-config/references/decision-brief.md)). Feed Confirmed/Default decisions into Phase 4 and Deferred ones into `design.md` Open Questions. Stop if any choice contradicts a ticket `## Decisions` row (`confirmed_decision`).

## Phase 4: Write & validate OpenSpec change

1. **Scaffold & propose:** follow `openspec-propose` when installed; otherwise use the CLI steps in `../../sdlc-config/references/openspec.md` (`openspec new change "<change>"`, skip if Phase 0 found it). If OpenSpec is off, write all four sections into `$SCRATCH/<id>-plan.md` and note it in the report.
2. **Write artifacts** (check `openspec status --change "<change>" --json` and `openspec instructions <artifact> --change "<change>" --json`):
   - `proposal.md`: Why (`<ID>` + ADRs), In/Out of Scope, drift reconciliation, affected capabilities (or `skip_specs: true` + reason).
   - `specs/<capability>/spec.md`: delta specs (`ADDED`/`MODIFIED`/`REMOVED Requirements`, RFC 2119, `#### Scenario:` WHEN/THEN). Skip if `skip_specs: true`.
   - `design.md`: layer-by-layer changes (`{{layers}}` order), paired files, invariants, `Ticket decision <n>` links, `## Design Review` per [`../../sdlc-config/references/design-review.md`](../../sdlc-config/references/design-review.md) (or `N/A — <reason>`), Decisions, Risks/Trade-offs, Open Questions.
   - `tasks.md`: `- [ ] X.Y` checkboxes in `{{layers}}` order (or `openspec/config.yaml` rule), each with verification.
3. **Validation loop (max 3 rounds):**
   - `openspec validate "<change>" --strict --json` (ignore expected "no deltas" only when `skip_specs: true`).
   - Check `openspec/config.yaml` `rules:` manually.
   - Run `python3 -I <config>/scripts/design_check.py design openspec/changes/<change>/design.md` (add `--blast-radius done` after blast radius) and `output_lint.py --kind artifact` on `design.md`.
   - Fix format/structure issues yourself; never guess scope/behavior/confirmed-decision fixes (add as Open Question with Decision Brief). After 3 failed rounds, report `Validation: FAIL` and recommend **Refine**.
4. **Local commit (do not push):**
   ```bash
   git add openspec/changes/<change>/
   git commit -m "<{{repo.commit_pattern}} with summary 'OpenSpec plan: <ticket title>'>"
   ```
   After Refine, commit as `OpenSpec plan: refine <what changed>`. Next: **MUST read** [`kickoff-report.md`](kickoff-report.md).

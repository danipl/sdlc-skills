# Wild Frontend Designer — Promotion, Rules & Close-out

## 1. Promote loved patterns (Phase 2.5)

When the user wants a design promoted into guidelines:
1. Extract into a shared component in `{{ui.components_dir}}` with typed props and export from `{{ui.components_index}}`.
2. Create or extend **one** session OpenSpec change at `openspec/changes/visual-review-<topic>/` (`Ticket: to be set at close-out` in `proposal.md`, delta spec for `{{ui.design_specs}}`, `design.md`, `tasks.md`), run `openspec validate <change>`, and fix warnings.
3. Record in `Promoted patterns` in the session log.

## 2. Save standing UI rules (Phase 2.6)

When the user states a general UI rule: save as `feedback` memory, apply to the current screen, check/fix or list other screens breaking it. Offer once (critical `rules_change`: always asks) to add it to `AGENTS.md` (or `{{ui.rules_doc}}`) and `{{rules.ui}}` via `sdlc-config`. Never write rules into `CLAUDE.md` or other provider files.

## 3. Phase 3 — Close-out ("finish", "let's wrap up", "termina")

Run steps 1–5 without asking, then ask once (step 6):
1. **Full checks:** run the full verification gate and `openspec validate <change>` (if a change exists). Fix failures you caused; report warnings in untouched files. Stop the stack only if the user asks (`../sdlc-manual-test/scripts/stack_stop.py`).
2. **Umbrella ticket (`sdlc-ticket-create`):** title `Visual review polish: <screens>`, stage `review`, unassigned. Problem / Goal / Scope (grouped by screen from log) / Out of Scope (created tickets + known gaps) / DoD (passing checks + browser widths checked).
3. **Rename branch & OpenSpec change:**
   ```bash
   git branch -m feature/visual-review <branch from {{repo.branch_pattern}}, slug visual-review-<slug>>
   mv openspec/changes/visual-review-<topic> openspec/changes/<id>-visual-review-<topic>
   ```
   Update the ticket link in `proposal.md` and re-validate (skip OpenSpec steps if no change exists).
4. **Commit** all session changes by path (excluding `Pre-existing local changes` from log) using `{{repo.commit_pattern}}` (one bullet per screen in body; one commit per `{{rules.commit_groups}}` group).
5. **Archive** OpenSpec change (if present): in `direct` mode now; in `pr` mode at merge time.
6. **Ask once (gate `land`):** offer `{{repo.integration}}` choices (`integration-pr.md` or `integration-direct.md`, without manual-test option since every change was browser-checked). **Recommendation:** land it — every change was checked in the browser. In `pr` mode, ask **ready for review or draft** in manual mode or on `autonomy.gates.land: ask` (in auto mode, reuse the existing recommendation unless no clear recommendation exists). Follow that mode's steps (squash title `feat(<ID>): Visual review polish: <screens>` or `fix`).
7. **Comment on related tickets** whose slice was completed here (name commit/PR and exact part done).
8. **Final report (`# Visual Review: [<ID>] <screens>`):** lint with `output_lint.py --kind report` before sending. Include landing commit/PR + ticket links, check results, excluded files, created tickets, known gaps, `## Decisions`, and `**Next step:**`. For the final chat report, omit optional analysis sections that do not apply instead of printing `N/A`; keep required facts and the final line.

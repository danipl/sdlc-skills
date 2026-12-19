# Tasks

## 1. SKILL

- [x] 1.1 Write `skills/sdlc-config/references/ticket-decisions.md`. Verify: `output_lint.py --kind artifact --template` prints `RESULT PASS`.
- [x] 1.2 Add the `## Decisions` section and its rule to the `sdlc-ticket-create` body template. Verify: a sample ticket body built from the template has the table after Dependencies.
- [x] 1.3 Update the `sdlc-grill` Phase 5 mapping. Verify: the mapping names `## Decisions` for Confirmed Decisions and Accepted Defaults.
- [x] 1.4 Kickoff: read the table in Phase 1, compare in Phase 3.5 and 4.3, cite rows in `design.md` (Phase 4.2). Verify: `wc -l skills/sdlc-ticket-kickoff/SKILL.md` is under 500.
- [x] 1.5 `design-review.md`: Decisions cite ticket decision rows. Verify: `output_lint.py --kind artifact --template` prints `RESULT PASS`.
- [x] 1.6 `sdlc-ticket-audit` section 5: contradiction check against the table. Verify: the check is listed in the audit report template section "Consistency checks".

## 2. Verification gate

- [x] 2.1 Dry run: kickoff analysis of epic SK-19's own Decisions table names its rows. Verify: the analysis lists rows 1 to 11 as confirmed decisions.
- [x] 2.2 Run the verification gate (`lint`, `typecheck`, `test` from `.agents/sdlc.yaml`). Verify: every command passes.

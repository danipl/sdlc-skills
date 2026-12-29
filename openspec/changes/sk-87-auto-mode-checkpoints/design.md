# Design: [SK-87] Update auto-mode rules for PR and manual-test checkpoints

## Context

See `proposal.md` for motivation and scope. The current rules in `skills/sdlc-config/references/autonomy.md`, `integration-pr.md`, and `skills/sdlc-manual-test/references/test-loop-and-report.md` require routine stops in auto mode. The active SK-82 delta also requires an upfront ready/draft answer in auto mode.

This is wave 2 after SK-86. Describe the shared files as they will be after SK-86 lands: SK-86 shortens chat report templates and updates the `report-format` spec, while ticket and PR body formats stay unchanged. SK-87 must coordinate its edits with those report-template changes and must not revert them. SK-86 is named here because `output-standard.md`, kickoff/epic/manual-test report references, and related shared files overlap with this change.

## Goals / Non-Goals

**Goals:**
- Let auto mode use existing recommendations for ready/draft and only the final manual-test ticket-comment and local-stack questions.
- Keep per-check developer answers, manual-mode questions, explicit `autonomy.gates` `ask` overrides, critical stops, and verification/failure stops.
- Keep the global `autonomy.auto_mode: false` default and record automatic choices.
- Update the active SK-82 delta and its ready/draft eval together, without changing other SK-82 behavior.

**Non-Goals:**
- No new checkpoint engine or application data migration.
- No global auto-mode default change, manual-mode behavior change, ticket/PR body format change, critical-category change, AR-10, or `armarally` work.
- No implementation of SK-86 chat-output changes in this change.

## Layer-by-Layer Plan

1. **SKILL (`skills/`):**
   - `AGENTS.md` and `.agents/sdlc.yaml`: record the explicitly approved routine auto-mode exception in project rules. Keep `autonomy.auto_mode: false`, `autonomy.critical`, `critical_extra`, Step 0, approval gates, and review blockers unchanged. The approval covers only these confirmed SK-87 edits; other rules changes still stop.
   - `skills/sdlc-config/references/autonomy.md`: update the `manual_test` and `land` gate rows, the never-skip list, and automatic-choice recording. State that auto mode skips ready/draft and only the final manual-test yes/no questions, while per-check answers and critical decisions remain.
   - `skills/sdlc-config/references/integration-pr.md`: replace the unconditional ready/draft stop with the existing recommendation logic in auto mode. Honor a prior user answer and `autonomy.gates.land: ask`; keep `no_clear_recommendation` and host draft-refusal stops.
   - `skills/sdlc-config/references/integration-direct.md`, `step0.md`, and `sdlc.template.yaml`: align the landing/manual-test references and configuration documentation with the same routine exception. Do not change the default or gate IDs.
   - `skills/sdlc-manual-test/SKILL.md` and `references/test-loop-and-report.md`: preserve the developer-decides invariant and every per-check answer. In auto mode, apply recommendations to the final ticket-comment and stack questions instead of asking them; manual mode keeps both questions.
   - `skills/sdlc-ticket-kickoff/SKILL.md` and `references/implement-and-close.md`, `skills/sdlc-epic-delivery/SKILL.md` and `references/waves-and-reports.md`, `skills/wild-frontend-designer/references/promotion-and-closeout.md`, and `skills/sdlc-pr-review/references/review-report.md`: update ready/draft and manual-test checkpoint references. Preserve SK-86 report-template edits and all existing Part lines and gate IDs.
   - `README.md` `## Skills` and `skills/sdlc-config/SKILL.md` `## Skill family`: update both sides together if a skill summary changes.
2. **SCRIPT (`skills/*/scripts/`):**
   - Reuse `skills/sdlc-config/scripts/sdlc_config.py` reference loading and configuration validation. Do not add a new checkpoint enforcement engine; the behavior remains in the shared skill contracts. Verify the existing auto-mode/gates manifest tests and Python compilation.
3. **CLI (`cli/`, `packaging/`):** N/A — no installer or packaging change.
4. **TEST (`test/`):**
   - Extend `test/python/test_sdlc_config.py` for the unchanged `auto_mode: false` default and explicit `gates.land: ask` reference loading.
   - Extend `test/python/test_check_skills.py` or `test/check_skills.py` static checks to protect the autonomy gate table, critical categories, Part lines, and paired-file rule.
   - Add focused eval scenarios for auto ready/draft, auto final manual-test choices with no fake pass, manual-mode questions, ask overrides, and critical/failure stops. Use deterministic output/file assertions and live multi-turn runs where the harness supports them.
   - Update `test/evals/scenarios/epic-delivery-pr-upfront-ready-draft.json` with the approved SK-82 reconciliation; preserve its other assertions.
5. **INFRA (`.github/`):** N/A — reuse the existing CI verification commands.
6. **DOCS (`README.md`, `docs/`, `openspec/`):**
   - Add the `autonomy` delta now; archive creates `openspec/specs/autonomy/spec.md`.
   - Update `openspec/changes/sk-82-epic-delivery-at-once/specs/epic-delivery/spec.md` only for the approved auto ready/draft behavior.
   - Update the README auto-mode explanation and paired catalog entries if their summaries change.

### File Changes

| File | Layer | Change |
| :--- | :--- | :--- |
| `AGENTS.md` | DOCS / project rules | Add the approved auto-mode routine exception; preserve critical stops |
| `.agents/sdlc.yaml` | DOCS / project rules | Record the exception in rules; keep default and critical categories unchanged |
| `skills/sdlc-config/references/autonomy.md` | SKILL | Change routine auto gate behavior and recording rules |
| `skills/sdlc-config/references/integration-pr.md` | SKILL | Use recommendations for auto ready/draft; preserve overrides and stops |
| `skills/sdlc-config/references/integration-direct.md` | SKILL | Align direct-mode manual-test/landing references |
| `skills/sdlc-config/references/step0.md` | SKILL | Document the approved exception without changing Step 0 |
| `skills/sdlc-config/references/sdlc.template.yaml` | SKILL | Document the behavior; keep `auto_mode: false` |
| `skills/sdlc-manual-test/SKILL.md` | SKILL | Preserve per-check developer decisions |
| `skills/sdlc-manual-test/references/test-loop-and-report.md` | SKILL | Skip only final yes/no questions in auto mode |
| `skills/sdlc-ticket-kickoff/SKILL.md` and `references/implement-and-close.md` | SKILL | Align kickoff checkpoints after SK-86 report changes |
| `skills/sdlc-epic-delivery/SKILL.md` and `references/waves-and-reports.md` | SKILL | Align epic ready/draft behavior after SK-86 report changes |
| `skills/wild-frontend-designer/references/promotion-and-closeout.md` | SKILL | Align close-out ready/draft behavior |
| `skills/sdlc-pr-review/references/review-report.md` | SKILL | Preserve delegated landing behavior and SK-86 report changes |
| `README.md` and `skills/sdlc-config/SKILL.md` | DOCS / SKILL | Keep paired catalog summaries synchronized if changed |
| `openspec/changes/sk-87-auto-mode-checkpoints/specs/autonomy/spec.md` | DOCS | New autonomy behavior delta |
| `openspec/changes/sk-82-epic-delivery-at-once/specs/epic-delivery/spec.md` | DOCS | Approved companion update to active SK-82 delta |
| `test/python/test_sdlc_config.py` | TEST | Focused default and ask-override coverage |
| `test/python/test_check_skills.py` and `test/check_skills.py` | TEST | Focused static rule coverage |
| `test/evals/scenarios/` | TEST | Focused auto/manual/critical scenarios |
| `test/evals/scenarios/epic-delivery-pr-upfront-ready-draft.json` | TEST | Approved SK-82 ready/draft eval update |

### Project Invariants

- **Skills stay project-agnostic:** all project values remain in `.agents/sdlc.yaml`; skill text uses configuration placeholders and does not hardcode repository values.
- **Approval gates remain active:** auto mode passes only the two approved routine checkpoint groups. Critical decisions, explicit user approvals, and `plan.approve` still stop when required.
- **Step 0 and verification remain active:** configuration readiness, lint, design checks, tests, and failure stops are unchanged.
- **Paired files remain synchronized:** any catalog summary edit updates `README.md` `## Skills` and `skills/sdlc-config/SKILL.md` `## Skill family` together.
- **Gate IDs and Part lines remain intact:** no skill loses a gate ID or Part line. The approved routine exception does not remove or weaken a critical category.

## Design Review

### Code paths

```mermaid
flowchart TD
    A["sdlc_config.context_manifest (skills/sdlc-config/scripts/sdlc_config.py)"] --> B["autonomy gate resolution (skills/sdlc-config/references/autonomy.md)"]:::changed
    B --> C["PR ready/draft resolution (skills/sdlc-config/references/integration-pr.md)"]:::changed
    B --> D["manual-test final checkpoint resolution (skills/sdlc-manual-test/references/test-loop-and-report.md)"]:::changed
    C --> E["PR publish (skills/sdlc-config/references/integration-pr.md)"]:::changed
    D --> F["manual-test report decisions (skills/sdlc-manual-test/references/test-loop-and-report.md)"]:::changed
    B --> G["critical stop (skills/sdlc-config/references/autonomy.md)"]:::changed
    classDef changed fill:#fff8c5,stroke:#d29922,color:#111
```

```text
1. Auto PR path: context manifest → autonomy gate resolution [CHANGED] → ready/draft recommendation [CHANGED] → PR publish
2. Auto manual-test path: autonomy gate resolution [CHANGED] → per-check developer answer [UNCHANGED] → final recommendations [CHANGED] → report decisions
3. Critical path: autonomy gate resolution [CHANGED] → critical stop [CHANGED] → Decision Brief
```

### State machines

| State machine | Where | Status | States added / removed | Transitions added / removed / changed | Who reads it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Checkpoint resolution | `skills/sdlc-config/references/autonomy.md:31-112` | Changed | + `Auto routine choice`; - `Auto routine stop` for ready/draft and final manual-test questions | `Auto mode + clear recommendation -> Auto routine choice`; `ask override -> Manual ask`; `critical decision -> Critical stop` | Kickoff, epic delivery, manual test, PR integration |

```mermaid
stateDiagram-v2
    [*] --> ModeResolved
    ModeResolved --> ManualAsk: manual mode or ask override
    ModeResolved --> AutoRoutine: auto mode and clear recommendation
    ModeResolved --> CriticalStop: critical decision or no clear recommendation
    AutoRoutine --> RecordChoice: use existing recommendation
    ManualAsk --> RecordChoice: user answer
    CriticalStop --> DecisionBrief: ask user
    RecordChoice --> [*]
    DecisionBrief --> [*]
```

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `autonomy.md` | `skills/sdlc-config/references/autonomy.md:31-112` | Changed | Auto/manual gate and critical-stop rules | Every SDLC skill |
| `integration-pr.md` | `skills/sdlc-config/references/integration-pr.md:29-36,68-75` | Changed | PR ready/draft and publish rules | Kickoff, epic delivery, PR review, wild-frontend |
| `test-loop-and-report.md` | `skills/sdlc-manual-test/references/test-loop-and-report.md:20-44,56-83` | Changed | Manual-test check loop and final summary | Manual test and kickoff |

#### `autonomy.md` (changed)

```diff
-| `manual_test` ... the check loop itself always needs the developer
+| `manual_test` ... follow the recommendation for the run; per-check developer answers remain required
-| Before creating a PR ... Auto mode ... still stops once
+| Auto mode uses the existing ready/draft recommendation unless the user answered or `autonomy.gates.land: ask` applies
```

Backward compatible for manual mode and critical decisions; the routine auto behavior is the approved change.

#### `integration-pr.md` (changed)

```diff
-Always ask ready or draft before creating a PR (auto mode and gates cannot skip it)
+In auto mode use the existing recommendation; ask only for an explicit ask override or no clear recommendation
```

The prior user answer and host refusal behavior remain unchanged.

#### `test-loop-and-report.md` (changed)

```diff
-Ask 2 plain-text yes/no questions after the final summary
+In auto mode apply the existing ticket-comment and stack recommendations; manual mode asks both questions
+Per-check done/pass/bug/improvement/help answers remain required and no pass result is invented
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `autonomy.md` owns gate policy; integration and manual-test references own their existing flows |
| O | Holds | Existing recommendation logic is reused instead of adding a parallel checkpoint engine |
| L | N/A — no new implementation of an existing programmatic interface | The change edits shared instruction contracts |
| I | Holds | Each reference keeps its existing gate contract and callers |
| D | Holds | Skills continue to depend on shared references and configuration placeholders |

**Patterns:** Strategy — auto, manual, and critical checkpoint resolution in `autonomy.md`, reusing the existing recommendation rules.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| Auto ready/draft choice | `integration-pr.md` recommendation rules (read file) | Extend | Reuse the existing recommendation instead of a new decision engine |
| Auto final manual-test choices | `test-loop-and-report.md` final recommendations (read file) | Extend | Reuse the existing ticket-comment and stack recommendations |
| `autonomy` living spec | `openspec/specs/` inventory and `autonomy.md` (`openspec list --specs`) | New | No living autonomy spec exists |
| Focused checkpoint evals | Existing manual-test and epic-delivery scenarios (grep `manual-test`, `ready-draft`) | Extend | Extend current scenarios without weakening no-fake-pass assertions |

### Blast radius

Not run — recommended: shared autonomy, PR, and manual-test contracts, paired catalog files, and project invariants

## Decisions

1. **Ticket decision 1 — routine auto checkpoints:** auto mode skips only ready/draft and the final manual-test yes/no questions. Per-check answers and critical stops remain. Alternative: skip the whole manual-test loop; rejected because it could invent pass results.
2. **Ticket decision 2 — coordinated rollout:** update project rules, autonomy/PR references, affected skills, specs, and tests together. Alternative: change only one reference; rejected because it leaves contradictory behavior.
3. **Ticket decision 3 — roles and overrides:** routine choices are automatic, critical choices stay with the user, and explicit `autonomy.gates` `ask` overrides remain binding. Alternative: let auto override `ask`; rejected because it breaks the configuration contract.
4. **Ticket decision 4 — failure modes:** verification, failure, security, data-loss, release, and other critical stops remain active. Alternative: bypass failures after an automatic choice; rejected.
5. **Ticket decision 5 — verifiability:** reuse lint and tests and add focused scenarios. Automatic choices use existing recommendations; if no clear recommendation exists, keep the critical `no_clear_recommendation` stop. Alternative: guess a routine option; rejected.
6. **Approved SK-82 reconciliation:** update its active delta and ready/draft eval together with SK-87, preserving all other SK-82 behavior. Alternative: leave the active contradiction; rejected.
7. **Approved project-rule edits:** `AGENTS.md` and `.agents/sdlc.yaml` may change only for these confirmed behaviors. The global default and critical categories remain unchanged.
8. **SK-86 dependency:** this is wave 2 after SK-86. Preserve its report-template changes and coordinate shared-file edits rather than reverting them. Alternative: overwrite shared reports with the older template; rejected.
9. **No new script engine:** reuse `sdlc_config.py` reference loading and validation. Alternative: build a new checkpoint engine; rejected because current enforcement is skill text and no new runtime behavior is needed.

## Risks / Trade-offs

- **No-fake-pass risk** → Keep every per-check developer answer in auto mode and add a negative eval assertion for invented passes.
- **Contradictory SK-82 spec/eval** → Update both together and preserve all unrelated SK-82 scenarios.
- **SK-86 shared-file drift** → Re-read SK-86 files when wave 2 starts and preserve its report-template changes.
- **Unclear recommendation** → Stop with `no_clear_recommendation`; do not guess ready/draft or stack actions.
- **Explicit ask override** → Keep the question even in auto mode and cover it with a focused scenario.
- **Approved rules edit** → Limit `AGENTS.md` and `.agents/sdlc.yaml` edits to the confirmed exception; other rules changes remain critical.

## Migration Plan

No data migration is needed. After SK-86 lands in wave 1, apply SK-87 to the resulting shared files, update the active SK-82 delta/eval with it, and run the lint loop, `python3 -I test/check_skills.py`, `python3 -m py_compile skills/*/scripts/*.py`, `npm test`, and `python3 -m unittest discover -s test/python`. Rollback reverts only the SK-87 routine exception and its focused tests; it must not revert SK-86 or unrelated SK-82 behavior.

## Open Questions

None — all approved decisions are recorded above. Re-read the SK-86 result when wave 2 starts; this is a dependency check, not an open design question.

# Design: [SK-94] Ask for auto mode at the start of a session

## Context

See `proposal.md`. Every skill runs `sdlc_config.py ready --skill <name>` first (Step 0). With `autonomy.auto_mode: false`, `autonomy.md` is not loaded (`sdlc_config.py:163`), so the rule for the question must be in `step0.md`, which every skill reads.

## Layer-by-Layer Plan

1. **SKILL (`skills/`):**
   - `references/step0.md` section 0.5: the order that resolves the mode, the fixed question, and the session duration. Remove the "only" sentence.
   - `references/autonomy.md` sections 1 and 2: the same rules in full, with examples.
   - `references/sdlc.template.yaml`: comments for `auto_mode`.
   - `sdlc-grill/SKILL.md`: the auto mode invariant. `sdlc-epic-delivery/SKILL.md`: remove the `auto-mode` trigger.
2. **SCRIPT:** `sdlc_config.py ready --skill <name>` prints one `AUTO_MODE:` line.
3. **CLI:** N/A — the installer does not change.
4. **TEST:** unit tests for the new line, static checks for the rule text, live test scenarios, and no `CI` variable for live test agents.
5. **INFRA:** N/A — the workflows do not change.
6. **DOCS:** `AGENTS.md`, `.agents/sdlc.yaml`, `README.md`, and the `autonomy` spec.

### Project Invariants

- **Project-agnostic skills:** the rules use only `autonomy.auto_mode` and the CI variable.
- **Approval gates:** each gate and critical category stays. Auto mode needs a user signal, a Yes, or a saved `true`.
- **Step 0:** the configuration gate still runs first; the question comes after it.
- **Auto mode rule:** the fourth invariant changes, as Ticket decision 5 approves.
- **Paired files:** the skill catalog summaries do not change.

## Design Review

### Code paths

```mermaid
flowchart TD
    A["main ready (skills/sdlc-config/scripts/sdlc_config.py)"]:::changed --> B["auto_mode_line (skills/sdlc-config/scripts/sdlc_config.py) NEW"]:::new
    B --> C["Step 0.5 mode rule (skills/sdlc-config/references/step0.md) CHANGED"]:::changed
    C -->|signal, saved true, or CI| D["Gate rules (skills/sdlc-config/references/autonomy.md) CHANGED"]:::changed
    C -->|no signal| E["Yes / No question (skills/sdlc-config/references/step0.md) NEW"]:::new
    E --> D
    classDef new fill:#d4f8d4,stroke:#2da44e,color:#111
    classDef changed fill:#fff8c5,stroke:#d29922,color:#111
```

```text
1. Signal: main ready [CHANGED] → auto_mode_line [NEW] → Step 0.5 mode rule [CHANGED] → gate rules
2. No signal: main ready [CHANGED] → auto_mode_line prints ask [NEW] → Yes / No question [NEW] → gate rules
3. CI: auto_mode_line prints off (CI) [NEW] → gate rules, no question
4. Config not ready: main ready prints RESULT NOT_READY → no AUTO_MODE line, no question
```

### State machines

| State machine | Where | Status | States added / removed | Transitions added / removed / changed | Who reads it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Auto mode of a session | `skills/sdlc-config/references/autonomy.md:15` | Changed | + `Asking` | + `Unknown → Asking`, `Asking → On / Off`; - `On → default` at the end of a task | Every sdlc skill with a gate |

```mermaid
stateDiagram-v2
    [*] --> Unknown
    Unknown --> On: on signal or saved true
    Unknown --> Off: off signal or CI
    Unknown --> Asking: no signal
    Asking --> On: Yes
    Asking --> Off: No or unclear
    On --> Off: user says off
    Off --> On: user says on
    note right of Asking: NEW
```

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `sdlc_config.py ready` | `skills/sdlc-config/scripts/sdlc_config.py:285` | Changed | `auto_mode_line` (new) | Step 0 of all 13 skills |
| `step0.md` | `skills/sdlc-config/references/step0.md:36` | Changed | Section 0.5 | All 13 skills |
| `autonomy.md` | `skills/sdlc-config/references/autonomy.md:15` | Changed | Section 1 | Every skill with a gate |

#### `sdlc_config.py ready` (changed)

```diff
 OK <path> (for sdlc-ticket-kickoff)
+AUTO_MODE: ask | on (sdlc.yaml) | off (CI)
 LOAD: <config>/references/principles.md
 RESULT READY
```

Compatible: one added line. `RESULT` stays the last line. No line for `sdlc-config`, `sdlc-ticket-research`, or a call without `--skill`.

#### `step0.md` (changed)

```diff
-Default auto mode is off unless the user turns it on for this task or the saved value is true.
+First match wins: user's words → AUTO_MODE line → ask Yes / No and end the turn.
```

#### `autonomy.md` (changed)

```diff
-It lasts until the current task ends.
+It lasts for the whole session, until the user changes it.
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `auto_mode_line` only reports the saved mode; the skill reads the user's words |
| O | Holds | The skills get the question from Step 0 with no edit in each `SKILL.md` |
| L | N/A — no new implementation of an existing interface | — |
| I | Holds | Skills that do not ask get no line |
| D | Holds | Skills depend on Step 0, not on the config file |

**Patterns:** None

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `auto_mode_line` | `context_manifest` in `sdlc_config.py` (read the file) | New | It returns reference paths; the mode is a different fact |
| Yes / No question | `decision-brief.md` (grep "question") | New | A full brief is too long for a fixed question in each session |
| Live test scenarios | `grill-readonly-one-question.json` (listed the scenarios) | Extend | Same fixture and assertion types |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| Mode question | 11 skills through Step 0 | 12 live scenarios with no signal | High | Task 3.3: those prompts say "auto mode off" |
| `ready` output | `test_sdlc_config.py`, agents that read the output | `test_sdlc_config.py` | Low | `RESULT` stays the last line |
| CI detection | `run_evals.py` runs agents with `CI=true` in GitHub Actions | `test_evals.py` | Medium | Task 3.4: remove `CI` from the agent environment |
| Triage in CI | `triage-ci.md` runs an agent in CI | none for the question | Medium | Task 3.1: unit test for `CI=true` |

**Outside this repository:** users who run a skill with a script and no `CI` variable get the question. They add "auto mode off" or "auto mode on" to the prompt.

## Decisions

1. **Ticket decisions 1, 2, 6, 8, 9, 10:** Step 0.5 resolves the mode in this order: user's words, `AUTO_MODE` line, question.
2. **Ticket decision 3:** `sdlc-grill` uses the `decision` gate in every call.
3. **Ticket decision 4:** the mode is a session value. A limit that the user names, such as "auto mode for SK-94", still ends with that ticket.
4. **Ticket decision 5:** the invariant, `AGENTS.md`, and `step0.md` point to the gate table. The user approved this rule change in the grill.
5. **Ticket decision 7:** the script holds the list of skills that do not ask.
6. **Ticket decisions 11 and 14:** no change to categories, overrides, or the default value.
7. **Ticket decisions 12 and 13:** update 12 prompts and remove the epic trigger.
8. **(auto) The script prints the mode.** Alternative: text rules only. Rejected, because an agent can miss a text rule, and the ticket needs the question first.
9. **(auto) The question is fixed text with no recommendation.** Alternative: a full Decision Brief. Rejected, because it only asks for a preference.
10. **(auto) An unclear reply means off.** Alternative: ask again. Rejected, because off is the safe value.
11. **(auto) The two auto mode scenarios use a precise idea.** With a vague idea, the agent correctly stopped on `no_clear_recommendation`. Alternative: let auto mode pass that stop. Rejected, because it weakens a critical decision.
12. **Send the linted feedback report verbatim in `sdlc-pr-feedback`.** The user asked for this fix here. The live test failed on and off, also on `main`, because the agent rewrote the report after the lint.

## Risks / Trade-offs

- **An agent ignores the question** → the script line, a static check, and a live scenario cover it.
- **A later, riskier task runs in auto mode** → critical decisions still stop, and each report shows the mode.

## Open Questions

None.

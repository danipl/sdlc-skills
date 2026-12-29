# Design: [SK-88] New session handoff after ticket creation

## Context

See `proposal.md` for motivation. Ticket-create close-out currently recommends `sdlc-ticket-audit` after creation, and its report templates repeat that handoff. The audit skill examines existing tickets, code, and OpenSpec state; a new ticket can wait in backlog for a teammate. This plan describes code after SK-86 (`sk-86-shorten-chat-reports`) and SK-87 (`sk-87-auto-mode-checkpoints`) land. It preserves their chat-report and auto-mode changes and coordinates shared README and catalog edits. `skip_specs: true` means no living spec edits.

## Goals / Non-Goals

**Goals:**
- Replace immediate post-creation audit recommendations with an explicit new implementation session.
- Keep `sdlc-ticket-audit` for existing-ticket review and pre-work sizing.
- Keep tickets in backlog and unassigned until a teammate starts them.
- Preserve Step 0, approval gates, confirmed decisions, and paired catalog synchronization.
- Add focused static checks without changing runtime behavior.

**Non-Goals:**
- SK-86 chat output and SK-87 auto-mode gate changes.
- Forced implementation, AR-10, armarally, living spec edits, and runtime API, data, UI, or dependency changes.

## Layer-by-Layer Plan

### 1. SKILL (`skills/`)
- `skills/sdlc-ticket-create/SKILL.md` and `references/templates-and-reports.md`: remove immediate audit recommendations and propose a new `sdlc-ticket-kickoff` session for the first subtask or `sdlc-epic-delivery` for the epic.
- `skills/sdlc-grill/SKILL.md` and `references/checklist-and-record.md`: clarify the post-grill implementation handoff; keep audit for pre-work sizing only.
- `skills/sdlc-ticket-audit/SKILL.md`: clarify that audit examines existing tickets, while preserving its research, read-only, and confirmed-decision guards.
- `skills/sdlc-config/SKILL.md` `## Skill family`: update the audit summary only if its description changes; keep it paired with `README.md` `## Skills`.
- `skills/sdlc-ticket-kickoff/SKILL.md` and `skills/sdlc-epic-delivery/SKILL.md` are unchanged because they already provide the implementation-session targets.

### 2. SCRIPT (`skills/*/scripts/`)
N/A — no helper script changes; reuse the existing lint, design-check, and static-test harness.

### 3. CLI (`cli/`, `packaging/`)
N/A — no installer or packaging changes.

### 4. TEST (`test/`)
- `test/check_skills.py`: add focused static checks for post-creation handoff text and paired catalog synchronization.
- `test/python/test_check_skills.py`: add focused tests for those checks; reuse `test_paired_files.py` for paired-section behavior.
- No runtime behavior changes.

### 5. INFRA (`.github/`)
N/A — existing CI verification commands remain unchanged.

### 6. DOCS (`README.md`, `docs/`, `openspec/`)
- Update `README.md` `## Skills` in sync with `skills/sdlc-config/SKILL.md` `## Skill family` if the audit description changes.
- Update the README Define diagram only if it contains a post-creation audit recommendation; the current diagram has no such handoff edge, so leave it unchanged.
- Preserve SK-86 report-template edits and SK-87 auto-mode edits in shared files; do not revert them.
- Leave all living specs unchanged.

## Project Invariants

- Skills stay project-agnostic; project values remain in `.agents/sdlc.yaml`.
- Step 0 and all approval gates remain active; no ticket, branch, or tracker stage changes automatically.
- Paired catalog files stay synchronized when their summaries change.

## Design Review

### Code paths

```mermaid
flowchart TD
    A["ticket-create close-out (skills/sdlc-ticket-create/SKILL.md)"]:::changed --> B["report next steps (skills/sdlc-ticket-create/references/templates-and-reports.md)"]:::changed
    B --> C["first-subtask kickoff or epic delivery (skills/sdlc-ticket-kickoff/SKILL.md; skills/sdlc-epic-delivery/SKILL.md)"]
    D["audit scope (skills/sdlc-ticket-audit/SKILL.md)"]:::changed --> E["existing-ticket review"]
    F["handoff and catalog checks (test/check_skills.py)"]:::changed --> G["focused unit tests (test/python/test_check_skills.py)"]:::changed
    classDef changed fill:#fff8c5,stroke:#d29922,color:#111
```

```text
1. Creation handoff: ticket-create close-out [CHANGED] → report next steps [CHANGED] → first-subtask kickoff or epic delivery
2. Audit scope: audit scope [CHANGED] → existing-ticket review
3. Static check failure: handoff and catalog checks [CHANGED] → existing ERROR reporting
```

### State machines

N/A — no state machine is added or changed; ticket stage remains backlog until a teammate starts it.

### Interfaces and implementations

N/A — no runtime interface, public function, API, or schema changes; focused checks reuse the existing test harness.

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | N/A — documentation and test-only change | — |
| O | N/A — no runtime extension point | — |
| L | N/A — no interface implementation | — |
| I | N/A — no interface change | — |
| D | N/A — no runtime dependency change | — |

**Patterns:** None

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| Session handoff targets | `skills/sdlc-ticket-kickoff/SKILL.md` and `skills/sdlc-epic-delivery/SKILL.md` (read Phase routing) | Reuse | Existing skills already start implementation sessions |
| Static handoff and catalog checks | `check_catalog` and `check_living_spec_guards` in `test/check_skills.py`; `test_paired_files.py` (grep and read) | Extend | Add focused assertions to the existing static gate |

### Blast radius

Not run — recommended: paired catalog files and protected Step 0 and approval-gate invariants

## Decisions

1. **Ticket decision 1:** After creation or grilling, propose implementation or epic delivery instead of immediate audit. Alternative: keep immediate audit, rejected because a new ticket can remain in backlog.
2. **Ticket decision 2:** Reuse lint and tests; add focused checks for handoff text and catalog sync. Alternative: no new checks, rejected because regressions could leave old audit text or catalog drift.
3. **Agent decision 1 — `skip_specs: true`:** Make no living spec edits because this is documentation and static-check work with no spec-level behavior change. Alternative: delta specs would invent requirements for unchanged behavior.
4. **Agent decision 2 — README Define diagram:** Update it only if it contains a post-creation audit recommendation; otherwise leave it unchanged. Alternative: unconditional rewriting would alter unrelated flow documentation.
5. **Agent decision 3 — focused static checks:** Check handoff text and paired catalog sync without changing runtime behavior. Alternative: runtime changes are unnecessary for this documentation fix.
6. **Wave 3 coordination:** After SK-86 and SK-87 land, preserve their report and auto-mode changes in shared files and update only the SK-88 audit handoff and catalog rows.

## Risks / Trade-offs

- **Audit removed too broadly** → Keep existing-ticket audit and pre-work sizing; change only post-creation recommendations.
- **Paired catalog drift** → Update both catalog sections together and add a focused synchronization check.
- **Proposal becomes forced implementation** → Propose a new session only; keep tickets backlog and unassigned until a teammate starts them.
- **Shared-file conflict with SK-86 or SK-87** → Describe the post-landing code and preserve both siblings' changes.
- **Old audit text remains** → Search skill, README, and report-template occurrences and cover them with focused static checks.

## Open Questions

None — research and decisions are approved.

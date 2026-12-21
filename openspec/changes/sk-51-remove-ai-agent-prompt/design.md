# Design

## Context

See `proposal.md` for motivation and scope. Seven Markdown files under `skills/` reference `AI Agent Prompt` or `ai-agent-prompt.md`. No script, test, CLI file, or living spec under `openspec/specs/` references either string.

## Goals / Non-Goals

**Goals:**
- Remove `skills/sdlc-config/references/ai-agent-prompt.md` and every `AI Agent Prompt` or `ai-agent-prompt` reference across the 6 affected skills.
- Keep `sdlc-ticket-kickoff` compatible with older tickets that still contain an `## AI Agent Prompt` block by ignoring it silently.
- Keep all approval gates, critical decision categories, `SKILL.md` Part lines, and Step 0 configuration gates unchanged.

**Non-Goals:**
- Modifying existing issues in GitHub or other trackers.
- Changing PR description rules or `openspec/specs/`.

## Layer-by-Layer Changes

### 1. SKILL (`skills/`)
- Delete `skills/sdlc-config/references/ai-agent-prompt.md`.
- Update 6 `SKILL.md` files:
  - `skills/sdlc-config/SKILL.md`: remove `AI Agent Prompt` from the frontmatter description (line 3) and remove the `references/ai-agent-prompt.md` row from the shared references table (line 57).
  - `skills/sdlc-ticket-create/SKILL.md`: remove `AI Agent Prompt` from the frontmatter description (line 3), confirmation fields (line 64), and body template (lines 146–150). Also remove it from the format note (lines 156–158), quality gate (lines 179–180), and single/epic report templates (lines 226, 255).
  - `skills/sdlc-ticket-kickoff/SKILL.md`: update Phase 3 step 1 (lines 186–187) to extract Problem, Goal, Scope, Out of Scope, and Definition of Done while ignoring extra trailing sections in older tickets. Rename the Phase 3 alignment table row `Ticket prompt usable as-is` (line 207) to `Ticket usable as-is`.
  - `skills/sdlc-pr-review/SKILL.md`: remove `AI Agent Prompt` from the frontmatter description (line 3), `metadata.workflow` (line 19), and the full-review output instruction (lines 214–216).
  - `skills/sdlc-ticket-audit/SKILL.md`: remove `AI Agent Prompt` from the `UPDATE` rule (line 161) and apply step 2 (line 428). Remove row 2 (`AI Agent Prompt`) from the consistency checks table (line 257) and report table (line 362), and renumber rows 3–11 to 2–10.
  - `skills/wild-frontend-designer/SKILL.md`: remove `/ AI Agent Prompt` from the Phase 3 umbrella ticket body checklist (line 225).
- Layers `SCRIPT`, `CLI`, `TEST`, `INFRA`, and `DOCS`: no changes required.

### Paired Files & Project Invariants
- **Paired files (`Skill catalog`):** `README.md` (`## Skills`) and `skills/sdlc-config/SKILL.md` (`## Skill family`) are not modified.
- **Invariant 1 (project-agnostic skills):** no project-specific values are introduced into any skill.
- **Invariant 2 (approval gates):** no approval gate or critical decision category is removed or weakened.
- **Invariant 3 (Step 0):** every skill keeps its Step 0 reference and configuration gate intact.

### File Changes

| File | Action | Summary |
| :--- | :--- | :--- |
| `skills/sdlc-config/references/ai-agent-prompt.md` | Delete | Remove obsolete prompt format reference |
| `skills/sdlc-config/SKILL.md` | Modify | Remove description mention and reference table row |
| `skills/sdlc-ticket-create/SKILL.md` | Modify | Remove prompt section, rules, quality gate item, and report mentions |
| `skills/sdlc-ticket-kickoff/SKILL.md` | Modify | Update Phase 3 extraction (ignore extra trailing legacy sections) and alignment table |
| `skills/sdlc-pr-review/SKILL.md` | Modify | Remove prompt mentions in description, metadata, and review output |
| `skills/sdlc-ticket-audit/SKILL.md` | Modify | Remove prompt from UPDATE rule, consistency checks (renumber 2–10), and apply step |
| `skills/wild-frontend-designer/SKILL.md` | Modify | Remove prompt from umbrella ticket checklist |

## Design Review

N/A — instruction-only deletion and text updates across Markdown skill files in the SKILL layer; no code paths, interfaces, state machines, or new modules change.

## Decisions

- **Ticket decision 1 (Outcome & scope):** Delete `skills/sdlc-config/references/ai-agent-prompt.md` and remove all `AI Agent Prompt` references across the 6 skills in this dedicated ticket, keeping PR description changes separate.
- **Ticket decision 2 (Rollout & compatibility):** Legacy tickets that still contain `## AI Agent Prompt` are silently ignored by `sdlc-ticket-kickoff` and no longer flagged by `sdlc-ticket-audit`.
- **Ticket decision 3 (Verifiability):** Verify with the full CI suite (`npm test`, `python3 -I test/check_skills.py`, `python3 -m unittest discover -s test/python`, and template lint) plus a repository grep confirming zero `AI Agent Prompt` or `ai-agent-prompt` references under `skills/` and `README.md`.
- **Audit checklist renumbering:** Remove row 2 (`AI Agent Prompt`) from both tables in `skills/sdlc-ticket-audit/SKILL.md` and renumber rows 3–11 to 2–10 so the numbering stays contiguous. Alternative: keep a gap at row 2; rejected because gaps confuse report readers.

## Risks / Trade-offs

- **Broken relative links after deleting `ai-agent-prompt.md`** → Mitigated by removing all links in the same change and running `python3 -I test/check_skills.py`, which checks every Markdown link and `references/` path under `skills/` and `README.md`.
- **Template style regressions in edited `SKILL.md` files** → Mitigated by running `output_lint.py --kind artifact --template` across all skill files and references.

## Open Questions

None.

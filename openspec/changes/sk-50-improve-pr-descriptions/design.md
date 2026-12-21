# Design

## Context

See `proposal.md` for motivation and scope. Currently, `skills/sdlc-config/references/integration.md`
defines a 5-section PR body (`Why`, `What changes`, `Non-functional impact`, `Risks and how to review`,
`How it was tested`) plus a footer with `OpenSpec:`. `skills/sdlc-config/scripts/output_lint.py --kind pr`
enforces `PR_SECTIONS = ("Why", "What changes", "Non-functional impact")` and performs no process-noise
check.

## Goals / Non-Goals

**Goals:**
- Define the 6-section PR body format in `integration.md` and `output-standard.md` so human and AI
  reviewers can understand what was delivered, why and how it works, and the Design Review and blast
  radius highlights without reading workflow artifacts.
- Enforce the 5 required sections (`Summary`, `Why`, `How`, `Design analysis`, `Non-functional impact`)
  in `output_lint.py --kind pr` as `ERROR` with no legacy alias for `What changes`.
- Emit non-blocking `WARN` lines in `output_lint.py --kind pr` when prose outside code blocks mentions
  `sdlc-*` skill names or `OpenSpec`, respecting `communication.allow`.
- Provide a worked example in `pr-body-example.md` with a Mermaid flow, an interface diff block, and
  a blast radius table that passes `--kind pr`.
- Keep tests and `openspec/specs/pr-description/spec.md` in sync.

**Non-Goals:**
- Including `sdlc-ticket-research` (Context Brief) content in PR descriptions.
- Adding LLM eval scenarios under `sk-48-skill-eval-harness`.
- Supporting a temporary alias for `## What changes`.

## Layer-by-Layer Plan

1. **SKILL (`skills/sdlc-config/references/`):**
   - `integration.md`: Update the `### PR body` template to the 6 sections (`Summary`, `Why`, `How`,
     `Design analysis`, `Non-functional impact`, `How to review & test`). Specify how `Design analysis`
     summarizes `design.md` (Mermaid code-path flow, changed `stateDiagram-v2` if any, main interface
     code or diff blocks, 1–2 line summary of SOLID/patterns/reuse, blast radius table when run,
     `<details>` wrapping for large tables or more than 3 interface blocks, or `N/A — <reason>` for
     trivial changes). Restrict the footer to `Ticket: [<ID>](<ID-URL>)` and `Closes #<n>` (when
     configured). Ban `sdlc-*` skill names, internal script names, and `OpenSpec` links or mentions.
     Update the `{{repo.pr_template}}` rule to require the same 5 headings (`Summary`, `Why`, `How`,
     `Design analysis`, `Non-functional impact`).
   - `output-standard.md`: Update section 9 (`Enforcement`) so the `--kind pr` description names the 5
     required sections and the process-noise `WARN` check.
   - `pr-body-example.md`: Rewrite with a realistic PR body example (using a generic service example
     with a Mermaid flow, an interface `diff` block, and a blast radius table) that has zero workflow
     noise and passes both `--kind artifact --template` and `--kind pr`.
2. **SCRIPT (`skills/sdlc-config/scripts/output_lint.py`):**
   - Update module docstring for `--kind pr`.
   - Change `PR_SECTIONS` to `("Summary", "Why", "How", "Design analysis", "Non-functional impact")`.
   - Add `PR_NOISE_RE = re.compile(r"\b(sdlc-[a-z0-9-]+|openspec)\b", re.I)` and a helper
     `check_pr_noise(body, allow, warn)` called when `args.kind == "pr"`. It scans `(n, t)` from
     `body` (already produced by `strip_code(lines)`, which removes fenced code blocks, blanks inline
     code spans, and skips `lint-off` regions). For each match, if the lowercase matched token is not
     in `allow` (and for `sdlc-*` matches, `"sdlc-*"` is not in `allow`), emit a `WARN`:
     `process noise '%s': keep SDLC workflow terms out of PR descriptions`.
3. **CLI (`cli/`, `packaging/`):** N/A — no installer or packaging changes.
4. **TEST (`test/python/test_output_lint.py`):**
   - Update `PR_BODY` fixture to the 6-section layout.
   - Update `test_pr_body_missing_sections`, `test_pr_body_empty_section`,
     `test_pr_body_level_three_headings_and_case`, and `test_pr_body_heading_in_code_block_does_not_count`
     for the 5 required sections.
   - Add tests verifying: `## What changes` alone fails with missing-section errors; `sdlc-*` and
     `OpenSpec` mentions in prose emit `WARN` and still exit 0 (`RESULT PASS`); mentions inside
     fenced code blocks or inline backticks emit no warning; `communication.allow` suppresses warnings
     for allowed terms; `pr-body-example.md` passes `--kind pr` with zero `ERROR` and zero process-noise
     `WARN`.
5. **INFRA (`.github/`):** N/A — existing CI already runs `npm test`, `check_skills.py`, `unittest`,
   and `output_lint.py --kind artifact --template`.
6. **DOCS (`openspec/specs/pr-description/spec.md`):**
   - Updated via this OpenSpec change delta (`specs/pr-description/spec.md`), synced to main specs on
     archive.

### Paired Files and Project Invariants

- **Paired files (`Skill catalog`):** `README.md` (`## Skills`) and `skills/sdlc-config/SKILL.md`
  (`## Skill family`) are not touched.
- **Invariant 1 (project-agnostic skills):** All PR body rules stay project-agnostic; custom PR
  templates come from `{{repo.pr_template}}`, issue links from `{{tracker.issue_url}}`, close lines
  from `{{repo.closes_pattern}}`, and allowed terms from `communication.allow`.
- **Invariant 2 (approval gates):** No approval gate is removed or weakened.
- **Invariant 3 (Step 0):** No `SKILL.md` Step 0 block or `Part:` line is modified.

### File Changes

| File | Layer | Action | Summary |
| :--- | :--- | :--- | :--- |
| `skills/sdlc-config/references/integration.md` | SKILL | Modify | Update `### PR body` template, Design analysis rules, footer, and noise ban |
| `skills/sdlc-config/references/output-standard.md` | SKILL | Modify | Update section 9 `--kind pr` required sections and noise warning reference |
| `skills/sdlc-config/references/pr-body-example.md` | SKILL | Modify | Rewrite worked example with Mermaid flow, interface diff, and blast radius |
| `skills/sdlc-config/scripts/output_lint.py` | SCRIPT | Modify | Update `PR_SECTIONS` to 5 sections and add `check_pr_noise` (`WARN`) |
| `test/python/test_output_lint.py` | TEST | Modify | Update `--kind pr` tests and add legacy-rejection, noise, and allow tests |
| `openspec/specs/pr-description/spec.md` | DOCS | Modify (on archive) | Sync updated PR description requirements and scenarios |

## Decisions

- **D1 (Ticket decision 1 — Outcome & scope):** Keep PR description improvements in SK-50, separate
  from any future work on `AI Agent Prompt` blocks.
- **D2 (Ticket decision 2 — PR body structure & length):** Use 6 compact sections (`Summary`, `Why`,
  `How`, `Design analysis`, `Non-functional impact`, `How to review & test`), summarizing Design
  Review and blast radius in `Design analysis` with `<details>` for large tables or more than 3
  interface blocks.
- **D3 (Ticket decision 3 — Preview analysis & skill-noise rules):** Source `Design analysis` only
  from `design.md` (Design Review and Blast radius), not from `sdlc-ticket-research`. Exclude
  `sdlc-*` skill names, internal script names, and `OpenSpec` links/mentions; keep only `Ticket:` and
  `Closes #<n>` in the footer.
- **D4 (Ticket decision 4 — Contracts & sync):** Require 5 non-empty sections (`Summary`, `Why`,
  `How`, `Design analysis`, `Non-functional impact`) as `ERROR` in `output_lint.py --kind pr`, and
  emit `WARN` on `sdlc-*` or `OpenSpec` prose mentions outside code blocks, respecting
  `communication.allow`.
- **D5 (Ticket decision 5 — Rollout & compatibility):** Remove `What changes` cleanly with no legacy
  alias and land as a breaking Conventional Commit (`feat(SK-50)!: ...`) so Release Please records
  the breaking template change.
- **D6 (Ticket decision 6 — Verifiability):** Verify with the standard CI suite, an updated
  `pr-body-example.md` passing `--kind pr`, new `test_output_lint.py` unit tests, and updated
  `pr-description` spec scenarios.
- **D7 (Process-noise scan reuses `strip_code`):** Run `check_pr_noise` on the `body` list already
  produced by `strip_code(lines)` rather than writing a second fence/backtick parser. This keeps
  fenced blocks, inline backticks, and `lint-off` regions consistent across all lint rules.

## Risks / Trade-offs

- **Breaking `--kind pr` check for existing templates** → Documented as a breaking Conventional Commit
  (`feat(SK-50)!: ...`) so Release Please surfaces the migration in release notes.
- **False-positive `WARN` in repos that genuinely talk about `sdlc-*` or `OpenSpec` (such as this repo)**
  → Emitted as non-blocking `WARN` (never `ERROR`), ignores fenced code blocks and inline backticks,
  and respects `communication.allow` in `.agents/sdlc.yaml`.

## Design Review

### Code paths

```mermaid
flowchart LR
    K["sdlc-ticket-kickoff / sdlc-epic-delivery (skills/sdlc-config/references/integration.md)"] -->|writes PR body| M["output_lint.main (skills/sdlc-config/scripts/output_lint.py)"]
    M --> S["strip_code (skills/sdlc-config/scripts/output_lint.py)"]
    M --> C["check_pr_sections [CHANGED] (skills/sdlc-config/scripts/output_lint.py)"]
    M --> N["check_pr_noise [NEW] (skills/sdlc-config/scripts/output_lint.py)"]
    C -->|missing or empty section| E["ERROR + RESULT FAIL (exit 1)"]
    N -->|prose mentions sdlc-* or OpenSpec not in allow| W["WARN + RESULT PASS (exit 0)"]

    classDef new fill:#d4edda,stroke:#28a745
    classDef changed fill:#fff3cd,stroke:#ffc107
    class N new
    class C changed
```

```text
1. Lint valid PR body (happy path): integration.md template → output_lint.main → strip_code → check_pr_sections [CHANGED] → check_pr_noise [NEW] → RESULT PASS (exit 0)
2. Missing or legacy section: output_lint.main → check_pr_sections [CHANGED] → ERROR missing section → RESULT FAIL (exit 1)
3. Process noise in prose: output_lint.main → strip_code → check_pr_noise [NEW] → WARN process noise → RESULT PASS (exit 0)
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `PR_SECTIONS` | `skills/sdlc-config/scripts/output_lint.py:148` | Changed | `output_lint.py` `check_pr_sections` (changed) | `sdlc-ticket-kickoff`, `sdlc-epic-delivery`, `test/python/test_output_lint.py` |
| `check_pr_noise` | `skills/sdlc-config/scripts/output_lint.py` | New | `output_lint.py` `check_pr_noise` (new) | `output_lint.py` `main` (`--kind pr`) |

#### `PR_SECTIONS` (changed)
```diff
- PR_SECTIONS = ("Why", "What changes", "Non-functional impact")
+ PR_SECTIONS = ("Summary", "Why", "How", "Design analysis", "Non-functional impact")
```

This change is intentionally breaking (Ticket decision 5): PR bodies using `## What changes` without
`Summary`, `How`, and `Design analysis` fail `--kind pr` with exit code 1.

#### `check_pr_noise` (new)
```python
PR_NOISE_RE = re.compile(r"\b(sdlc-[a-z0-9-]+|openspec)\b", re.I)

def check_pr_noise(body, allow, warn):
    """PR kind only. Warn when prose outside code blocks mentions sdlc-* or OpenSpec,
    unless allowed in communication.allow."""
    ...
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `check_pr_sections` checks heading presence and content; `check_pr_noise` checks prose workflow noise |
| O | Holds | New PR noise check is added as a separate helper function without modifying `strip_code` or `check_pr_sections` |
| L | N/A — no inheritance or interface substitution | — |
| I | Holds | `check_pr_noise` takes only `(body, allow, warn)`, not the full CLI `args` or config object |
| D | N/A — standalone stdlib CLI script with callback injection (`warn`) | — |

**Patterns:** None.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `check_pr_noise` code-stripping | `strip_code` in `skills/sdlc-config/scripts/output_lint.py:80` (read file) | Reuse | Already removes fenced blocks, blanks inline backticks, and honors `lint-off` |
| `check_pr_noise` allow-list loading | `load_project_terms` in `skills/sdlc-config/scripts/output_lint.py:118` (read file) | Reuse | Already returns lowercased `communication.allow` from `.agents/sdlc.yaml` |
| `PR_NOISE_RE` pattern | `WARN_PHRASES` in `skills/sdlc-config/scripts/output_lint.py:54` (read file) | New | `WARN_PHRASES` matches literal substrings across all kinds; noise check is `--kind pr` only and needs a regex for `sdlc-*` |

### Blast radius

Not run — recommended: changed CLI contract `output_lint.py --kind pr` (`PR_SECTIONS`) has callers outside this change (`sdlc-ticket-kickoff`, `sdlc-epic-delivery`, and downstream repositories using `sdlc-skills`)

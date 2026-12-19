# Design

## Context

See `proposal.md` for the reason. Facts today (`98137c4`):

- `integration.md` "Publish" step 3 takes the PR title from `{{repo.pr_title_pattern}}`; the
  template default is `[{ID}] {title}` (`sdlc.template.yaml:39`).
- `code-host.md:19` marks `--subject` / `--squash-message` as optional on `pr-merge`.
- `output_lint.py --kind commit` (lines 222–233) checks length, period, mood, and the blank line. It
  lints ticket-branch commits (`[{ID}] {summary}`) and landing titles alike.
- `sdlc_config.readiness` (lines 160–215) returns blocking problems only; `ready` has no warning line.
- `checks.yml` runs on `pull_request` with the default event types (no `edited`).

## Goals / Non-Goals

**Goals:**
- Under `release_please`, the commit that lands on `main` is Conventional, and a wrong title is
  stopped before the merge (skill lint, `ready`, and CI).

**Non-Goals:**
- Ticket-branch commit format. History rewrite. `release.mode: auto`.

## Layers

| Layer | Change |
| :--- | :--- |
| SKILL | Template, `integration.md`, `code-host.md`, `output-standard.md`, one example config, three `SKILL.md` lint lines |
| SCRIPT | `sdlc_config.py` release rules and warnings; `output_lint.py --landing` |
| CLI | None |
| TEST | New cases in `test_sdlc_config.py` and `test_output_lint.py` |
| INFRA | `pr-title` job in `checks.yml` |
| DOCS | None |

Paired files: the "Skill catalog" sections (`## Skills` in `README.md`, `## Skill family` in
`skills/sdlc-config/SKILL.md`) do not change.

Invariants: "Skills stay project-agnostic" holds: the rules read only `release.mode`,
`squash_title_pattern`, `merge_method`, `integration`, and `pr_title_pattern`. "Every skill starts
with Step 0" and the approval gates do not change: the lint is one more check inside the `land` steps.

## File changes

| File | Change |
| :--- | :--- |
| `skills/sdlc-config/scripts/sdlc_config.py` | `release_problems`, `warnings`; `ready` prints `WARN` lines |
| `skills/sdlc-config/scripts/output_lint.py` | `--landing` flag and `is_conventional` |
| `skills/sdlc-config/references/sdlc.template.yaml` | One title source; `pr_title_pattern` commented out |
| `skills/sdlc-config/references/integration.md` | Title table, Publish step 3, Land step 2 |
| `skills/sdlc-config/references/code-host.md` | `pr-merge` always passes the squash title |
| `skills/sdlc-config/references/output-standard.md` | Section 8 and section 9 command |
| `skills/sdlc-config/examples/youtrack-pr.yaml` | Drop the ignored `pr_title_pattern` |
| `skills/sdlc-ticket-kickoff/SKILL.md`, `skills/sdlc-epic-delivery/SKILL.md`, `skills/sdlc-pr-review/SKILL.md` | Lint the title before `pr-create` and `pr-merge` |
| `.github/workflows/checks.yml` | `pr-title` job; `edited` event type |
| `test/python/test_sdlc_config.py`, `test/python/test_output_lint.py` | New cases |

## Design Review

### Code paths

```mermaid
flowchart TD
    K["Phase 6 land (skills/sdlc-ticket-kickoff/SKILL.md)"]:::changed --> I["Publish and Land (skills/sdlc-config/references/integration.md)"]:::changed
    E["Phase 4 land (skills/sdlc-epic-delivery/SKILL.md)"]:::changed --> I
    P["Close-out (skills/sdlc-pr-review/SKILL.md)"]:::changed --> I
    I --> L["main --landing (skills/sdlc-config/scripts/output_lint.py)"]:::changed
    L --> C["is_conventional (skills/sdlc-config/scripts/output_lint.py)"]:::new
    L --> G["load (skills/sdlc-config/scripts/sdlc_config.py)"]
    I --> M["pr-create and pr-merge (skills/sdlc-config/references/code-host.md)"]:::changed
    S["Step 0 ready (skills/sdlc-config/scripts/sdlc_config.py)"]:::changed --> R["release_problems (skills/sdlc-config/scripts/sdlc_config.py)"]:::new
    S --> W["warnings (skills/sdlc-config/scripts/sdlc_config.py)"]:::new
    CI["pr-title job (.github/workflows/checks.yml)"]:::new --> L
    classDef new fill:#d4f7d4
    classDef changed fill:#fff2b3
```

```text
1. Landing: skill land step [CHANGED] → integration.md title from squash_title_pattern [CHANGED] → output_lint.main --landing [CHANGED] → is_conventional [NEW] → pr-create / pr-merge with the same title [CHANGED]
2. Step 0: sdlc_config.main ready [CHANGED] → readiness → release_problems [NEW]; warnings [NEW] → WARN lines
3. CI: pr-title job [NEW] → output_lint.main --landing [CHANGED] → is_conventional [NEW]
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `output_lint.py --kind commit` | `skills/sdlc-config/scripts/output_lint.py` | Changed | — | skill text, `checks.yml`, `test_output_lint.py` |
| `is_conventional` | `skills/sdlc-config/scripts/output_lint.py` | New | — | `output_lint.main` |
| `release_problems` | `skills/sdlc-config/scripts/sdlc_config.py` | New | — | `readiness` |
| `warnings` | `skills/sdlc-config/scripts/sdlc_config.py` | New | — | `sdlc_config.main`, tests |
| `sdlc_config.py ready` | `skills/sdlc-config/scripts/sdlc_config.py` | Changed | — | Step 0 of every skill |

#### `output_lint.py --kind commit` (changed)
```diff
-output_lint.py --kind report|artifact|commit|step|pr [--template] [FILE]
+output_lint.py --kind report|artifact|commit|step|pr [--template] [--landing] [FILE]
+  --landing (with --kind commit): the subject is the title that lands on the default branch
+  (PR title or squash subject). With release.mode: release_please, a non-Conventional subject
+  is an ERROR.
```
Compatible: without `--landing` the output does not change.

#### `is_conventional` (new)
```python
CONVENTIONAL = re.compile(r"^[a-z]+(\([^()\s]+\))?!?: \S")

def is_conventional(subject):
    """True for 'type(scope)!: text' with a lowercase type; scope and '!' are optional."""
```

#### `release_problems` (new)
```python
def release_problems(cfg):
    """[(key, problem)] for release.mode release_please: squash_title_pattern must start with
    '{cc_type}'; integration pr needs merge_method squash. Defaults come from the template."""
```

#### `warnings` (new)
```python
def warnings(cfg):
    """[(key, problem)] that do not block: pr_title_pattern set while merge_method is squash."""
```

#### `sdlc_config.py ready` (changed)
```diff
+WARN repo.pr_title_pattern: ignored with merge_method squash; the PR title comes from squash_title_pattern
 OK .agents/sdlc.yaml (for sdlc-ticket-kickoff)
 RESULT READY
```
Compatible: `WARN` lines come before the `OK` line; the `RESULT` line and exit code rules do not change.

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `release_problems` and `warnings` each check one concern; `is_conventional` only matches text |
| O | Holds | `readiness` adds one call, like `triage_problems` |
| L | N/A — no implementation of an existing interface | — |
| I | Holds | `--landing` is opt-in; other kinds do not see it |
| D | Holds | Both scripts read the config through `sdlc_config.load` / `get` |

**Patterns:** None.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `release_problems` | `triage_problems` in `sdlc_config.py` (read) | Extend | Same shape: a list of `(key, problem)` added to `readiness` |
| `warnings` | none (grep "warn" in `sdlc_config.py`) | New | `readiness` is blocking only; a warning must not change `RESULT` |
| `is_conventional` | `changelog_sections` match in `sdlc-release` (grep "feat") | New | That is a changelog grouping regex in config, not a check of the subject form |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `sdlc_config.py ready` | Step 0 of every skill (`step0.md` 0.1); every example config | `test_every_example_config_is_ready_for_every_skill` | Medium | Task 3.1: examples ready with no `WARN`; Task 1.4: drop the ignored key |
| `output_lint.py --kind commit` | branch commit lint in every skill (`output-standard.md` section 9) | `test_output_lint.py` | Medium | Task 3.2: `[SK-1] Add x` passes without `--landing` |
| `checks.yml` trigger | every job reruns on a PR title or body edit | none | Low | — |
| `sdlc.template.yaml` | `sdlc-config` setup writes new configs from it | none | Low | — |

**Outside this repository:** projects that installed the skills and use `release_please` with a
`[{ID}]` squash title fail `ready` after they update. The `NOT_READY` line names the key and the fix.

## Decisions

- **D1. `--landing` flag (auto).** The Conventional check runs only with `--landing`, because
  `--kind commit` also lints ticket-branch commits, which keep `[{ID}] {summary}` (Out of Scope). The
  DoD case holds: `--kind commit --landing` fails `[SK-1] Add x` and passes `feat(SK-1): Add x`.
- **D2. Warning for any squash project (auto).** The `pr_title_pattern` warning fires whenever
  `merge_method` is squash, not only under `release_please`, because the key is ignored in every
  squash project (Scope bullet 1).
- **D3. Generic Conventional form.** Any lowercase type passes (`feat`, `fix`, `docs`, `chore`, ...).
  Release Please decides which types reach the changelog.
- **D4. `edited` event.** The workflow adds `edited` so a title change reruns the check. Every job
  reruns on an edit; the cost is about two minutes of CI.
- **D5. Defaults.** A missing `merge_method` counts as `squash` and a missing `squash_title_pattern`
  as `{cc_type}({ID}){bang}: {title}`, as the template says.

## Risks / Trade-offs

- [A user edits the commit title in the GitHub merge dialog] → CI cannot see it. The skills pass
  `--subject`, and the `pr-title` job covers the default title.

## Open Questions

N/A — no open architectural questions.

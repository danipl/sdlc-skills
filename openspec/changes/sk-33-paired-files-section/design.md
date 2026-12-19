# Design

## Context

See `proposal.md` for the reason. Facts today:

- `pr_review_checks.py:83` reads `rules.paired_files` and marks a group FAIL when some, but not all,
  of its `files` are in `git diff --name-only base...HEAD`.
- `triage_signals.py:522` adds an `invariant` reason `paired_files:<name>` when any file of a group
  is in the diff. Triage reads the config from the base commit (`config_at`).
- `sdlc_config._parse` uses a real YAML parser (PyYAML, Ruby, or yq), so a list item can be a mapping.
- `README.md` has fenced `bash` blocks whose lines start with `#`. A heading scan that ignores fences
  would stop a section early.

## Goals / Non-Goals

**Goals:**
- A README edit outside `## Skills` no longer fails the "Skill catalog" check or raises its triage reason.
- Path-string groups behave exactly as today.

**Non-Goals:**
- Line-regex scopes. Content comparison of the two sections.

## Layers

| Layer | Change |
| :--- | :--- |
| SKILL | `sdlc.template.yaml` and `step0.md` document `{ path, section }` |
| SCRIPT | New `skills/sdlc-config/scripts/paired_files.py`; `pr_review_checks.py` and `triage_signals.py` call it |
| CLI | None |
| TEST | New `test/python/test_paired_files.py`; new cases in `test_review_scripts.py` and `test_triage.py` |
| INFRA | None |
| DOCS | `.agents/sdlc.yaml` "Skill catalog" group scoped |

Paired files: the "Skill catalog" sections (`## Skills` in `README.md`, `## Skill family` in
`skills/sdlc-config/SKILL.md`) do not change.

Invariants: "Skills stay project-agnostic" holds: the heading text lives only in `.agents/sdlc.yaml`.

## File changes

| File | Change |
| :--- | :--- |
| `skills/sdlc-config/scripts/paired_files.py` | New matcher module |
| `skills/sdlc-pr-review/scripts/pr_review_checks.py` | Paired-files loop calls `touched_in_repo`; details name the section |
| `skills/sdlc-pr-triage/scripts/triage_signals.py` | Paired-files loop calls `touched_in_repo` |
| `skills/sdlc-config/references/sdlc.template.yaml` | Comment example of `{ path, section }` |
| `skills/sdlc-config/references/step0.md` | `rules.paired_files` row names the section form |
| `.agents/sdlc.yaml` | "Skill catalog" sides become `{ path, section }` |
| `test/python/test_paired_files.py` | New unit tests for the matcher |
| `test/python/test_review_scripts.py`, `test/python/test_triage.py` | New cases for a scoped group |

## Design Review

### Code paths

```mermaid
flowchart TD
    R["main (pr_review_checks.py)"]:::changed --> T["touched_in_repo (paired_files.py)"]:::new
    S["compute (triage_signals.py)"]:::changed --> T
    T --> H["hunks (paired_files.py)"]:::new
    T --> V["git show base/head file"]
    T --> M["touched_sides (paired_files.py)"]:::new
    M --> SR["section_range (paired_files.py)"]:::new
    classDef new fill:#d4f7d4
    classDef changed fill:#fff2b3
```

```text
1. Review check: pr_review_checks.main [CHANGED] → paired_files.touched_in_repo [NEW] → touched_sides [NEW] → section_range [NEW]
2. Triage signal: triage_signals.compute [CHANGED] → paired_files.touched_in_repo [NEW] → touched_sides [NEW]
3. Heading missing: section_range returns None → touched_sides counts the whole file and adds a note
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `rules.paired_files[].files[]` | `.agents/sdlc.yaml` schema | Changed | — | `pr_review_checks.py`, `triage_signals.py`, skill text |
| `touched_in_repo` | `skills/sdlc-config/scripts/paired_files.py` | New | — | `pr_review_checks.main`, `triage_signals.compute` |
| `touched_sides` | `skills/sdlc-config/scripts/paired_files.py` | New | — | `touched_in_repo`, tests |

#### `rules.paired_files[].files[]` (changed)
```diff
-  - { name: "Skill catalog", files: ["README.md", "skills/sdlc-config/SKILL.md"] }
+  - name: "Skill catalog"
+    files:
+      - { path: "README.md", section: "## Skills" }
+      - { path: "skills/sdlc-config/SKILL.md", section: "## Skill family" }
```
Compatible: a plain string still means the whole file.

#### `touched_sides` (new)
```python
def sides(group):
    """[(path, section or None)] for a paired-files group; strings mean the whole file."""

def section_range(text, heading):
    """(first, last) 1-based lines of the section that starts at heading, or None if not found.
    Ends before the next heading of the same or a higher level; fenced code is skipped."""

def hunks(diff_text):
    """{path: [(old_start, old_count, new_start, new_count)]} from a `git diff -U0` output."""

def touched_sides(group, changed, file_hunks, old_text, new_text):
    """Pure: returns (touched paths, notes). old_text/new_text: path -> text or None."""
```

#### `touched_in_repo` (new)
```python
def touched_in_repo(root, base, head, group, changed):
    """Runs git (merge-base, diff -U0, show) and calls touched_sides. Returns (touched paths, notes)."""
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | The module only decides which sides a diff touched; reporting stays in each script |
| O | Holds | Both scripts call one function; a new scope kind would change only the module |
| L | N/A — no implementation of an existing interface |  — |
| I | Holds | Callers use one function; the pure parts are exposed for tests |
| D | Holds | `touched_sides` takes texts and hunks, not git; `touched_in_repo` is the thin git adapter |

**Patterns:** None.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `paired_files.py` | inline loops in `pr_review_checks.py:83` and `triage_signals.py:522` (grep "paired") | New | Two copies of a growing rule; one shared module in `sdlc-config/scripts/`, which both scripts already import from |
| `hunks` | `added_lines` in `pr_review_checks.py`, `diff_facts` in `triage_signals.py` (read) | New | Both keep added text only, not line numbers |

### Blast radius

Not run — recommended: the `rules.paired_files` schema changes (the string form still works)

## Decisions

- **D1. Markdown section only** (grill, confirmed). `section` is a heading line, matched after
  trimming spaces. The section runs from the heading to the line before the next heading of the same
  or a higher level, or to the end of the file. Lines inside ``` or ~~~ fences are never headings.
- **D2. Old and new versions.** Removed lines count against the section in the merge-base version;
  added lines count against the section in the head version. A row added at the end of the table is
  inside the new section.
- **D3. Fail closed** (grill, default). When a changed file exists in a version but the heading is
  not in it, any change to that file counts, and the note says, for example, `section "## Skills" not found in
  README.md`. A renamed heading therefore counts as a change.
- **D4. Triage reason only for touched sides.** Same reason id `paired_files:<name>` as today.
- **D5. Rules change in this PR** (grill, confirmed by the maintainer). Triage flags
  `.agents/sdlc.yaml` as a rules change, so a human reviews the PR.

## Risks / Trade-offs

- [A heading rename on one side only] → It counts as touched (D3), so the review asks for the other side.
- [Section text moved to another heading] → The scope follows the heading, not the content. The
  reviewer reads the diff, as the review checklist already says.

## Open Questions

N/A — every decision was settled in the grill.

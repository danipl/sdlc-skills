# `sdlc-pr-triage`

Four-layer, fail-closed triage deciding whether a reviewed pull request can auto-merge (`AUTO_MERGE`), needs human eyes (`HUMAN_REVIEW`), or is not ready yet (`BLOCKED`), both locally and in CI.

| Field | Value |
| :--- | :--- |
| **Part** | Evaluate |
| **Guards** | `review.post`, `triage.merge` |
| **Triggers** | `triage PR`, `triage the PR`, `can this PR auto merge`, `does this PR need a human`, `tria la PR`, `/sdlc-pr-triage` |
| **Source** | [`SKILL.md`](../../skills/sdlc-pr-triage/SKILL.md) · [`triage-schema.json`](../../skills/sdlc-pr-triage/references/triage-schema.json) · [`triage-ci.md`](../../skills/sdlc-pr-triage/references/triage-ci.md) |

## Goals delivered

```text
Goals delivered by sdlc-pr-triage:
- Verify prerequisites deterministically (CI green, fresh review/v1 record, verdict, resolved threads, not draft, mergeable, fresh base, no stop label, OpenSpec archived).
- Detect hard risk signals from base-commit config and diff without relying on a model (security, migrations, API contracts, CI files, destructive SQL, new deps, rules files, size, forks, custom signals).
- Run additive model judgment across 7 categories (security, breaking_change, data_loss, business_critical, architecture, invariant, behavior_drift) where the model can only add reasons, never remove them.
- Re-verify the verdict by script before acting (fail closed: any error, missing fact, or rejection becomes HUMAN_REVIEW or BLOCKED).
- Never merge in CI from the model stage and default to shadow mode (triage.auto_merge: false -> report "would merge" only).
- Emit machine-readable triage.json (triage/v1) and script-generated human-readable triage.md (plus actions.json on repo.host: other).
```

## Structured output

### `triage.json` schema (`triage/v1`)

Full JSON Schema: [`triage-schema.json`](../../skills/sdlc-pr-triage/references/triage-schema.json).

```json
{
  "schema": "triage/v1",
  "verdict": "AUTO_MERGE | HUMAN_REVIEW | BLOCKED",
  "shadow": true,
  "pr": { "number": 42, "url": "https://...", "title": "feat(SK-1): ..." },
  "head_sha": "<full-or-short-hex>",
  "base_sha": "<full-or-short-hex>",
  "ticket": "SK-1",
  "mode": "local | ci",
  "created_at": "<ISO-8601 timestamp>",
  "config_source": "<base sha>:<config path> | none (defaults)",
  "prerequisites": [
    {
      "id": "ci_green | review_record | review_verdict | threads_resolved | not_draft | mergeable | base_fresh | no_stop_label | openspec_archived",
      "result": "PASS | FAIL | NOT_CHECKED",
      "details": "<evidence>"
    }
  ],
  "reasons": [
    {
      "category": "<category>",
      "source": "signal | model",
      "rule": "<rule name>",
      "answer": "YES | UNSURE",
      "location": "path/file:line",
      "files": ["path/file"],
      "what": "<observed risk>",
      "check": "<one thing a human must look at>"
    }
  ],
  "judgment": [
    {
      "category": "security | breaking_change | data_loss | business_critical | architecture | invariant | behavior_drift",
      "answer": "YES | NO | UNSURE",
      "evidence": "<file:line or rationale>"
    }
  ],
  "reviewers": ["<login or team>"],
  "overrides": [
    {
      "key": "<config key>",
      "op": "= | += | -=",
      "from": null,
      "to": null,
      "direction": "tighten | loosen | null",
      "source": "prompt",
      "applied": true,
      "refused_because": "<reason if refused>",
      "text": "<raw override>"
    }
  ],
  "stats": { "files": 0, "lines_added": 0, "lines_removed": 0 },
  "tool": {}
}
```

### Layer 3 intermediate output (`<FOLDER>/judgment.json`)

```json
{
  "model": "<model-id>",
  "answers": [
    {
      "category": "security | breaking_change | data_loss | business_critical | architecture | invariant | behavior_drift",
      "answer": "YES | NO | UNSURE",
      "evidence": "<verified fact when NO>",
      "location": "<path:line when YES/UNSURE>",
      "what": "<risk summary when YES/UNSURE>",
      "check": "<what a human must inspect when YES/UNSURE>"
    }
  ]
}
```

### Human-readable report (`triage.md`)

Generated strictly by `scripts/triage_gate.py finalize` from `triage.json` (never hand-edited). On `verify` returning `REJECTED`, the skill falls back to `triage.fallback.md` with verdict `HUMAN_REVIEW`.

```text
Artifacts written outside repo (<FOLDER>):
  facts.json              # Layer 1-2 collected facts from base commit
  draft.json              # Preliminary verdict & hard signals
  judgment.template.json  # Template for Layer 3 model answers
  judgment.json           # Layer 3 additive model answers
  triage.json             # Final triage/v1 record
  triage.md               # Script-generated Markdown report
  actions.json            # Host-neutral action list (when repo.host: other)
```

## Workflow & gates

1. **Target & mode:** resolve PR and mode (`local` vs `ci`); prompt overrides pass via `--set k=v` (loosening refused in CI and never taken from PR/ticket text).
2. **Review record:** require fresh `review/v1` record matching head SHA (locally can invoke `sdlc-pr-review` embedded; CI without record -> `BLOCKED`).
3. **Collect (`triage_gate.py collect`):** runs Layers 1–2 from base-commit config; if `PRE_VERDICT BLOCKED`, skip judgment.
4. **Judgment (Layer 3):** write `<FOLDER>/judgment.json` covering all 7 categories.
5. **Finalize & verify (`triage_gate.py finalize`, `verify`):** emit `triage.json` + `triage.md` and validate consistency.
6. **Act (`triage_gate.py act`):** shadow mode stops at "would merge"; `AUTO_MERGE` uses `triage.merge`; `HUMAN_REVIEW` / `BLOCKED` use `review.post`.

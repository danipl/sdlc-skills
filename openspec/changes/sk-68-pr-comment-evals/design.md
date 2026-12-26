# Design

## Context

`.github/workflows/evals.yml` currently triggers only on `workflow_dispatch`. Adding `issue_comment` (`types: [created]`) allows triggering evals directly from a pull request comment, but `issue_comment` fires for any GitHub user who can comment on a public repository. Separating authorization into a secret-free `authorize` job guarantees that non-admin users never reach `environment: evals` or `AI_PROVIDER_API_KEY`.

## Goals / Non-Goals

**Goals:**
- Trigger `evals.yml` from `/evals` PR comments written only by the repository owner or repository admins (`permission == "admin"`).
- Keep `AI_PROVIDER_API_KEY` completely absent from the `authorize` job.
- Support optional arguments (`/evals` -> `smoke`, `/evals <tag>`, `/evals all`, `/evals skill:<name>`) with strict validation (`^[a-z0-9-]+$`).
- Post a concise pass/fail summary table and Actions run link back to the PR.
- Keep `workflow_dispatch` working identically.

**Non-Goals:**
- Adding `pull_request` automatic triggers or modifying `.github/workflows/checks.yml`.

## Layer-by-Layer Changes

### 1. INFRA (`.github/workflows/evals.yml`)
- Add `issue_comment: types: [created]` to `on:`.
- Add `authorize` job (no `environment:`, `permissions: { contents: read, pull-requests: read }`):
  - Fast `if:` pre-filter: `workflow_dispatch`, or `issue_comment` on a PR whose trimmed body starts with `/evals` and `author_association` is `OWNER`, `MEMBER`, or `COLLABORATOR`.
  - For `issue_comment`: queries `gh api repos/$REPO/collaborators/$COMMENTER/permission --jq .permission`; sets `allowed=true` only when exact result is `admin`. Fetches PR `head.sha` via `gh api repos/$REPO/pulls/$PR_NUMBER --jq .head.sha`. Parses the first line of the comment into `tag` (default `smoke`) or `skill` after regex validation (`^[a-z0-9-]+$`).
  - For `workflow_dispatch`: sets `allowed=true`, `ref=${{ github.sha }}`, and forwards `inputs.skill`, `inputs.tag`, `inputs.model`, `inputs.timeout`.
- Update `live-evals` job:
  - `needs: authorize`, `if: needs.authorize.outputs.allowed == 'true'`, `environment: evals`, `permissions: { contents: read, pull-requests: write }`.
  - Checks out `ref: ${{ needs.authorize.outputs.ref }}`.
  - Runs `python3 -I test/evals/run_evals.py --backend provider` with validated args.
  - Uploads `test/evals/output/` (`if: always()`).
  - Posts a PR comment (`if: always() && needs.authorize.outputs.pr_number != ''`) summarizing `summary.json` pass/fail counts, per-scenario status, and the workflow run URL.

### 2. DOCS & TEST (`test/evals/README.md`, `test/python/test_evals.py`)
- Document `/evals` PR comment syntax and admin-only security in `test/evals/README.md`.
- Extend `test_evals_workflow_is_manual_only_and_checks_is_llm_free` in `test/python/test_evals.py` to assert `authorize` job has no `environment: evals`, checks `collaborators/` `permission` for `admin`, and `live-evals` depends on `needs: authorize`.

## Design Review

### Code paths

```mermaid
flowchart LR
    Comment["PR comment /evals (GitHub)"]:::new --> Auth["authorize job (.github/workflows/evals.yml)"]:::new
    Dispatch["workflow_dispatch (GitHub)"] --> Auth
    Auth --> Perm["GitHub Collaborators Permission API"]:::new
    Auth --> Eval["live-evals job (.github/workflows/evals.yml)"]:::changed
    Eval --> Runner["run_evals.py (test/evals/run_evals.py)"]
    Eval --> Reply["PR summary comment (GitHub)"]:::new

    classDef new fill:#d4edda,stroke:#28a745
    classDef changed fill:#fff3cd,stroke:#d39e00
```

```text
1. Admin comments /evals on PR (happy path): PR comment [NEW] → authorize job [NEW] → Collaborators Permission API (admin) [NEW] → live-evals job [CHANGED] → run_evals.py → PR summary comment [NEW]
2. Non-admin comments /evals on PR: PR comment [NEW] → skipped by job if: or authorize job sets allowed=false → live-evals never starts and environment: evals secrets are never loaded
3. Manual workflow_dispatch: workflow_dispatch → authorize job (allowed=true) [NEW] → live-evals job [CHANGED] → run_evals.py
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `authorize.outputs` | `.github/workflows/evals.yml` | New | `allowed`, `ref`, `pr_number`, `skill`, `tag`, `model`, `timeout` | `live-evals` job |

#### `authorize.outputs` (new)
```yaml
outputs:
  allowed: ${{ steps.check.outputs.allowed }}
  ref: ${{ steps.check.outputs.ref }}
  pr_number: ${{ steps.check.outputs.pr_number }}
  skill: ${{ steps.check.outputs.skill }}
  tag: ${{ steps.check.outputs.tag }}
  model: ${{ steps.check.outputs.model }}
  timeout: ${{ steps.check.outputs.timeout }}
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `authorize` owns authentication and input parsing; `live-evals` owns execution, artifact upload, and PR reporting |
| O | Holds | Adding `issue_comment` reuses the same `live-evals` execution job as `workflow_dispatch` |
| L | N/A — YAML workflow, no type hierarchy | — |
| I | Holds | `authorize` exposes only validated scalar strings to `live-evals` |
| D | Holds | `live-evals` depends only on `needs.authorize.outputs.*`, independent of trigger event type |

**Patterns:** Gatekeeper — a secret-free `authorize` job validates identity and sanitizes inputs before the secret-bearing `live-evals` job runs.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| PR comment trigger in `evals.yml` | `.github/workflows/evals.yml` (read file) | Extend | Reuses existing `live-evals` job and `environment: evals` instead of duplicating the workflow |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `AI_PROVIDER_API_KEY` secret exposure on `issue_comment` | `.github/workflows/evals.yml` (`environment: evals`) | `test/python/test_evals.py` | High | Task 1.1 & 2.2: secret-free `authorize` job checks Collaborators Permission API `== "admin"` and validates args with `^[a-z0-9-]+$`; unit test verifies job isolation |
| Existing `workflow_dispatch` runs | Maintainers triggering `Actions -> evals` | `test/python/test_evals.py` | Low | `workflow_dispatch` sets `allowed=true` in `authorize` and forwards all 4 inputs unchanged |

**Outside this repository:** None (uses existing `evals` GitHub Actions environment and `GITHUB_TOKEN`).

## Decisions

- **Admin-only authorization via Collaborators Permission API:** Check `gh api repos/<repo>/collaborators/<user>/permission --jq .permission == "admin"` in a separate secret-free `authorize` job rather than trusting `author_association` alone, because `COLLABORATOR` includes non-admin write users.

## Risks / Trade-offs

- **Fork PR code execution after admin approval:** Because only the repo owner or an admin can trigger `/evals`, the admin implicitly reviews the PR diff before commenting `/evals`, and `authorize` pins checkout to the exact PR `head.sha` at trigger time.

## Open Questions

None.

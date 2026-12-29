---
name: sdlc-release
description: "Cut, bump, or publish a product release ('cut a release', 'create release', 'bump version', 'publish release', 'saca una release', '/sdlc-release'). Verifies default branch is clean and synced, collects unreleased commits since last semver tag or Release Please PR, recommends semver bump, drafts changelog with ticket links, stops for approval (release.publish), then tags/publishes, verifies workflows, and checks released tickets are closed."
user-invocable: true
triggers:
  - "cut a release"
  - "create release"
  - "bump version"
  - "publish release"
  - "saca una release"
  - "/sdlc-release"
---

# SDLC Release

Part: Evaluate · Guards: `release.publish` · [Principles](../sdlc-config/references/principles.md)

## Step 0 (mandatory, before anything else)

Follow [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md):
1. Run `python3 -I <config>/scripts/sdlc_config.py ready --skill sdlc-release`. If `NOT_READY`, stop and hand off to `sdlc-config`.
2. Load only files listed in `LOAD:` lines from `ready`.
3. Follow [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md).

`<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`. `P` = `{{release.tag_prefix}}` (default `v`). If `{{release.enabled}}` is false, say so and stop.

**Release modes (`{{release.mode}}`):** `tag` (annotated git tag + code host `release-create`), `release_please` (merge open `autorelease: pending` PR on GitHub), `auto` (`release_please` if open PR exists else `tag`), `workflow` (`workflow-run {{release.workflow}} {{release.workflow_input}}=<major|minor|patch>`).

## Phases 1–3: Check branch, collect commits & bump

1. Run `git fetch {{repo.remote}} {{repo.default_branch}} --tags`, `git status --porcelain`, `git rev-list --left-right --count {{repo.default_branch}}...<BASE>`, and `git tag -l "P*" | sort -V | tail -1`. Stop if working tree is dirty or local default branch is out of sync.
2. In `auto`/`release_please` on GitHub, check `gh pr list --repo {{repo.slug}} --state open --label "autorelease: pending" --json number,title,url` and summarize its diff/body if found.
3. Collect commits (`git log "${LAST:+$LAST..}<BASE>" --first-parent --format='%h %s'`). Semver bump (`P{{release.first_version}}` if no tag): `BREAKING CHANGE`/`!:` -> **major** (or minor while `<1.0.0`); `feat` -> **minor**; only `fix`/`perf`/`refactor`/`docs`/`chore`/`ci`/`test` -> **patch**.
4. Draft changelog grouped by `{{release.changelog_sections}}` with ticket links (`<ID-URL>`). Detect non-conventional commits (`grep -Ev '^[0-9a-f]+ (feat|fix|perf|revert|docs|style|refactor|test|build|ci|chore)(\([A-Za-z0-9-]+\))?!?: '`) and list them under the last section (warn in `release_please` mode that Release Please skips them).

## Phase 4: Approval gate (mandatory STOP — gate `release.publish`)

Never tag, merge, dispatch, or publish without explicit approval (critical category `release` stops auto mode too unless removed from `{{autonomy.critical}}`). Lint with `output_lint.py --kind report`. For chat reports, omit optional analysis sections that do not apply instead of printing `N/A`; keep `TL;DR`, required facts, `## Decisions`, and the final `Next step` or `Recommendation` line.

```markdown
# Release Ready: P<X.Y.Z>

> **TL;DR** — NEEDS YOUR DECISION: `<N>` commits ready for `P<X.Y.Z>` (`<last>` -> `P<X.Y.Z>`). **You need to:** approve the release or wait.

| Field | Value |
| :--- | :--- |
| **Mode** | tag + release / Release Please PR [#<pr>](<url>) / workflow `<name>` |
| **Version** | `<last or none>` -> `P<X.Y.Z>` (<patch / minor / major>) |
| **Changes** | `<N>` (`feat` `<a>`, `fix` `<b>`, other `<c>`) |
| **Tickets** | [<ID>](<url>), ... |
| **Non-conventional commits** | none / <list> |

### Draft changelog
- **<Section>:** ...

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

1. **Publish `P<X.Y.Z>`** — create the tag and release now. (Recommended)
2. **Wait** — do not release yet.

**Recommendation:** 1 — <reason>.
```

## Phases 5–8: Publish, verify, close tickets & report

5. **Publish:** `tag` -> run verification gate on `<BASE>`, write `$SCRATCH/release-notes-P<X.Y.Z>.md`, `git tag -a P<X.Y.Z> <BASE> -m "Release P<X.Y.Z>"`, `git push {{repo.remote}} P<X.Y.Z>`, code host `release-create`; `release_please` -> `pr-merge <pr>` (squash) + `pr-view`; `workflow` -> `workflow-run`.
6. **Verify:** `git fetch {{repo.remote}} --tags && git tag -l "P<X.Y.Z>"`, code host `release-view` + `runs-list` + `run-watch`, run `{{release.post_release_checks}}` and check `{{release.artifacts}}`.
7. **Tickets closed:** extract ticket IDs from `git log <prev>..P<X.Y.Z>`, run tracker `read` on each; if any is open, ask once (gate `ticket.update`; auto mode closes) to run `close-done` and verify.
8. **Final report:** lint with `output_lint.py --kind report` and send `# Release Published: P<X.Y.Z>` (TL;DR `DONE`/`FAILED`, table with `Release`, `Tag`, `Workflows`, `Post-release checks`, `Tickets verified closed`, `Non-conventional commits`, `## Decisions`, `**Next step:**`).

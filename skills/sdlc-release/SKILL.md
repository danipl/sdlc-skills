---
name: sdlc-release
description: "Product release workflow: use when creating, bumping, or publishing a release — e.g. 'cut a release', 'create release', 'bump version', 'publish release', 'prepare release', 'saca una release', '/sdlc-release'. Checks the default branch is clean and in sync, finds unreleased commits since the last semver tag (or an open Release Please PR), recommends a major/minor/patch bump, drafts a changelog grouped by type with ticket links, waits for approval, then tags and publishes (git tag + GitHub release, Release Please merge, or a release workflow, as .agents/sdlc.yaml says), verifies the release and its workflows, and checks every released ticket is closed."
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

> **Step 0 (mandatory, before anything else):** follow
> [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md). It starts with the
> configuration gate: `sdlc_config.py ready --skill sdlc-release`. When the result is `NOT_READY`, stop,
> hand off to `sdlc-config`, and resume this request when the config is ready.
>
> **Output standard (mandatory):** every output follows
> [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md):
> the fixed report skeleton (title, TL;DR with a status, facts table, fixed sections, `Next step` or
> `Recommendation` last), plain English, no AI slop, and findings as What / Why it matters / Fix.
> Lint artifacts, report files, and commit messages with `output_lint.py` before writing or sending them.

`<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`. `P` = `{{release.tag_prefix}}` (default `v`).
Tags look like `P1.2.3` (write the real prefix, for example `v1.2.3`). Scratch files go in `$SCRATCH` (session scratchpad, else `$TMPDIR`).
If `{{release.enabled}}` is false, say so and stop.

**Release mode** (`{{release.mode}}`):

| Mode | What publishes the release |
| :--- | :--- |
| `tag` | An annotated git tag on `<BASE>` + code host `release-create` |
| `release_please` | Merging the open Release Please PR (label `autorelease: pending`; GitHub only) |
| `auto` (default) | `release_please` when such a PR is open, otherwise `tag` |
| `workflow` | Dispatching `{{release.workflow}}` with input `{{release.workflow_input}}=<major\|minor\|patch>` |

```text
1 check branch & last tag -> 2 collect commits & bump -> 3 non-conventional commits -> 4 APPROVAL GATE -> 5 publish -> 6 verify -> 7 tickets closed -> 8 report
```

## Phase 1: Check the default branch and find the last tag

```bash
git fetch {{repo.remote}} {{repo.default_branch}} --tags
git status --porcelain
git rev-list --left-right --count {{repo.default_branch}}...<BASE>
git tag -l "P*" | sort -V | tail -1
```

Then, for mode `auto` or `release_please` on GitHub, look for the Release Please PR:
`gh pr list --repo {{repo.slug}} --state open --label "autorelease: pending" --json number,title,url`.
PR, CI, and release commands below are code-host operations from
[`code-host.md`](../sdlc-config/references/code-host.md).

- Dirty working tree, or the local default branch not in sync with `<BASE>`: stop and report what to
  clean or sync first.
- Pick the mode (table above). In `release_please` mode, read the PR's diff and body and summarize it.

## Phase 2: Collect unreleased commits and recommend a bump

```bash
LAST=$(git tag -l "P*" | sort -V | tail -1)
git log "${LAST:+$LAST..}<BASE>" --first-parent --format='%h %s'
```

Recommend the semver bump from Conventional Commits (first version: `P{{release.first_version}}` when
there is no tag yet):
- Any `BREAKING CHANGE` or `!:` → **major** (or minor while `< 1.0.0`; explain the choice).
- Any `feat` → **minor**.
- Only `fix`, `perf`, `refactor`, `docs`, `chore`, `ci`, `test` → **patch**.

Draft the changelog grouped by `{{release.changelog_sections}}` (first matching section wins). Link
every ticket id (`{{tracker.key_prefix}}-<n>`, and `#<n>` for GitHub / GitLab Issues) to its `<ID-URL>`.

## Phase 3: Non-conventional commits

```bash
git log "${LAST:+$LAST..}<BASE>" --first-parent --format='%h %s' \
  | grep -Ev '^[0-9a-f]+ (feat|fix|perf|revert|docs|style|refactor|test|build|ci|chore)(\([A-Za-z0-9-]+\))?!?: ' \
  || echo "none"
```

Put them in the changelog draft under the last section (in `release_please` mode, warn that Release
Please skips them).

## Phase 4: Approval gate (mandatory STOP)

```markdown
### Release Ready: P<X.Y.Z>

> **TL;DR** — NEEDS YOUR DECISION: `<N>` commits ready for `P<X.Y.Z>` (`<last>` → `P<X.Y.Z>`). **You need to:** approve the release or wait.

| Field | Value |
| :--- | :--- |
| **Mode** | tag + GitHub release / Release Please PR [#<pr>](<url>) / workflow `<name>` |
| **Version** | `<last or none>` → `P<X.Y.Z>` (<patch / minor / major>) |
| **Changes** | `<N>` (`feat` `<a>`, `fix` `<b>`, other `<c>`) |
| **Tickets** | [<ID>](<url>), ... |
| **Non-conventional commits** | none / <list> |

### Draft changelog
- **<Section>:** ...

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

1. **Publish `P<X.Y.Z>`** — create the tag and release now. (Recommended)
2. **Wait** — do not release yet.

**Recommendation:** 1 — <reason>.
```

Never tag, merge, dispatch, or publish without a clear yes in the chat (gate `release.publish`).
Publishing is the critical category `release` by default, so auto mode stops here too unless the
project removed `release` from `{{autonomy.critical}}`.

## Phase 5: Publish

- **`tag`:** run the verification gate on `<BASE>` first (unless already verified on this SHA). Write
  the approved changelog to `$SCRATCH/release-notes-P<X.Y.Z>.md`, then:
  ```bash
  git tag -a P<X.Y.Z> <BASE> -m "Release P<X.Y.Z>"
  git push {{repo.remote}} P<X.Y.Z>
  ```
  Then code host `release-create P<X.Y.Z>` with `$SCRATCH/release-notes-P<X.Y.Z>.md`.
- **`release_please`:**
  code host `pr-merge <pr>` (squash), then `pr-view <pr>` to confirm it merged.
- **`workflow`:**
  code host `workflow-run {{release.workflow}} {{release.workflow_input}}=<major|minor|patch>`.

## Phase 6: Verify the release and its workflows

```bash
git fetch {{repo.remote}} --tags && git tag -l "P<X.Y.Z>"
```
Then code host `release-view P<X.Y.Z>` and `runs-list`.

If a release workflow started, watch it (code host `run-watch`). Run
every command in `{{release.post_release_checks}}` and check every image or package in
`{{release.artifacts}}` (`{tag}` = the new tag). Report each as `PASS` or `FAIL`.

## Phase 7: Released tickets are closed

Collect every ticket id from the released commits (`git log <prev>..P<X.Y.Z> --format=%s%n%b`). Run
tracker `read` on each. If any is still open, list them and ask once (gate `ticket.update`; auto mode
closes them): close them as done? On yes,
tracker `close-done` for each and verify.

## Phase 8: Final report

```markdown
# Release Published: P<X.Y.Z>

> **TL;DR** — <DONE | FAILED>: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Release** | [P<X.Y.Z>](<release url>) |
| **Tag** | `P<X.Y.Z>` @ `<short-sha>` |
| **Workflows** | <run url> — PASS / FAIL / N/A (no release workflow) |
| **Post-release checks** | <each: PASS / FAIL> / none |
| **Tickets verified closed** | <IDs> / none |
| **Non-conventional commits** | none / <list> |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <e.g. "announce the release" or "fix the failed workflow <run url>">.
```

# `sdlc-release`

Cut, bump, publish, and verify a product release using `tag`, `release_please`, `auto`, or `workflow` mode, with an approval gate and post-release ticket verification.

| Field | Value |
| :--- | :--- |
| **Part** | Evaluate |
| **Guards** | `release.publish` (critical category `release` stops even in auto mode) |
| **Triggers** | `cut a release`, `create release`, `bump version`, `publish release`, `saca una release`, `/sdlc-release` |
| **Source** | [`SKILL.md`](../../skills/sdlc-release/SKILL.md) |

## Goals delivered

```text
Goals delivered by sdlc-release:
- Verify the default branch is clean and synced with <BASE> before preparing a release.
- Collect unreleased commits since the last semver tag (or inspect the open Release Please PR) and compute the recommended semver bump (major / minor / patch).
- Draft a changelog grouped by release.changelog_sections with ticket links and flag any non-conventional commits.
- Stop at gate release.publish before tagging, merging, dispatching, or publishing (stops even in auto mode).
- Publish via the configured mode (tag, release_please, auto, or workflow) and verify tags, releases, workflows, and post-release checks.
- Verify every referenced ticket in the release range is closed (offering close-done for any still open) and emit the final report.
```

## Structured output

### Phase 4 — Release Ready report (approval stop)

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

### Phase 8 — Release Published report

```markdown
# Release Published: P<X.Y.Z>

> **TL;DR** — <DONE | FAILED>: <one sentence summary>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Release** | <URL or PR link> |
| **Tag** | `P<X.Y.Z>` |
| **Workflows** | <status> |
| **Post-release checks** | <PASS / FAIL / list> |
| **Tickets verified closed** | <count / list> |
| **Non-conventional commits** | none / <list> |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <one concrete action>.
```

## Workflow & gates

1. **Phases 1–3:** fetch branch + tags, confirm clean/synced, find open `autorelease: pending` PR (when applicable), collect commits, calculate semver bump, draft changelog.
2. **Phase 4 (`release.publish`):** lint and send `# Release Ready:`; **STOP** for explicit approval.
3. **Phases 5–8:** publish (`tag` / `release_please` / `workflow`), verify tag/release/workflows/artifacts, verify released tickets are closed (ask once via `ticket.update` if any are open; auto mode closes), emit linted `# Release Published:`.

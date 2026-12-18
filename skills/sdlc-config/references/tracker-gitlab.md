# Tracker adapter — GitLab Issues

Used when `tracker.type: gitlab`. Implements the operations in `tracker-contract.md`.
Values: `GL = tracker.gitlab` — project `R = {{GL.project}}` (default `{{repo.slug}}`, for example
`group/app`), host `{{GL.host}}` (default `gitlab.com`).

## Ticket ids

A ticket id is `{{tracker.key_prefix}}-<n>`; it means issue `#<n>` in `R`. Accept `#<n>` from the user.
Link: `https://{{GL.host}}/R/-/issues/<n>`.

## Tools (first that works)

1. **A GitLab MCP server** when the harness has one loaded (`{{GL.mcp_server}}`).
2. **`glab` CLI** (logged in with `glab auth login`). Always pass `--repo R`.
3. **REST API** `https://{{GL.host}}/api/v4/projects/<url-encoded R>/issues/<n>` with header
   `PRIVATE-TOKEN: ${{GL.token_env}}`.

## Operations

| Operation | `glab` |
| :--- | :--- |
| `read` | `glab issue view <n> --repo R --output json` |
| `comments` | `glab issue view <n> --repo R --comments` |
| `whoami` | `glab api user` → `username` |
| `children` | epic issue's task list and linked items: `glab api projects/:id/issues/<n>/links` (with `{{GL.use_epics}}`: `glab api groups/<group>/epics/<epic-iid>/issues`) |
| `parent` | `Part of #<m>` in the body, or the issue's epic (`epic` field in `read`) |
| `search` | `glab issue list --repo R --all --search "<words>" --output json` |
| `list-epics` | `glab issue list --repo R --all --label "{{GL.epic_label}}"` (with `{{GL.use_epics}}`: `glab api groups/<group>/epics`) |
| `create` | `glab issue create --repo R --title "<t>" --description "$(cat <file>)" --label <type label> [--label {{GL.epic_label}}] --yes` |
| `edit` | `glab issue update <n> --repo R [--title …] [--description …] [--label X] [--unlabel Y]` |
| `comment` | `glab issue note <n> --repo R --message "$(cat <file>)"` |
| `set-stage <stage>` | swap labels: `glab issue update <n> --repo R --unlabel "<other stage labels>" --label "{{GL.stage_labels.<stage>}}"` (scoped labels like `workflow::in progress` replace each other automatically) |
| `close-done` | remove stage labels, then `glab issue close <n> --repo R` |
| `close-not-planned` | comment the reason (`Duplicate of #<m>` for duplicates; or the `/duplicate #<m>` quick action), then `glab issue close <n> --repo R` |
| `link-child` | with `{{GL.use_epics}}` (Premium): add the issue to the group epic (`glab api -X POST groups/<group>/epics/<epic-iid>/issues/<issue-id>`). Otherwise: a task list `- [ ] #<n>` in the epic body and `Part of #<epic>` in the child, plus `glab api -X POST projects/:id/issues/<epic>/links -f target_project_id=… -f target_issue_iid=<n>` |
| `unassign` | `glab issue update <n> --repo R --unassign` |
| `read-adr` | `adr.location: repo` → the file under `{{adr.path}}` (or the project wiki page) |

## Fields

| Concept | Mapping |
| :--- | :--- |
| Type | label from `{{GL.type_labels}}` (or the issue type `incident` / `task` when the project uses them) |
| Epic | `{{GL.epic_label}}` + `[Epic]` title, or a group epic with `{{GL.use_epics}}` |
| Stage | labels in `{{GL.stage_labels}}` (board lists are labels) |
| Assignee | never set when `{{tracker.keep_unassigned}}` |

## Facts to trust

- `Closes #<n>` in a merge request description closes the issue when the MR merges into the default
  branch; a squash commit pushed directly with the same line closes it too. Verify with `read`.

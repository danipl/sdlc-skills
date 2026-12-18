# Tracker adapter — YouTrack

Used when `tracker.type: youtrack`. Implements the operations in `tracker-contract.md`. All names come from `.agents/sdlc.yaml`:
`Y = tracker.youtrack`, `{{Y.base_url}}`, `{{Y.project}}`, `{{Y.mcp_server}}`, `{{Y.token_env}}`.

## Ticket ids

A ticket id is `{{tracker.key_prefix}}-<n>` (for example `TS-123`). Link it with
`{{tracker.issue_url}}`.

## Resolve the tools (3 tiers, first that works)

1. **Native MCP.** The harness has the `{{Y.mcp_server}}` server (or any `youtrack*` server) loaded.
   Call its tools directly: `get_issue`, `get_issue_comments`, `search_issues`, `create_issue`,
   `update_issue`, `add_issue_comment`, `link_issues`, `change_issue_assignee`, `get_article`.
2. **`mcporter` CLI** with a portable config search:
   ```bash
   MCPORTER_CFG="${MCPORTER_CONFIG:-}"
   if [ -z "$MCPORTER_CFG" ]; then
     for c in "$HOME/.config/mcporter.json" "$HOME/config/mcporter.json"; do
       [ -f "$c" ] && MCPORTER_CFG="$c" && break
     done
   fi
   mcporter call {{Y.mcp_server}}.get_issue issueId="<ID>" --config "$MCPORTER_CFG"
   ```
3. **REST** with a Bearer token from `${{Y.token_env}}`:
   ```bash
   curl -s -H "Authorization: Bearer $TOKEN" \
     "{{Y.base_url}}/api/issues/<ID>?fields=idReadable,summary,description,customFields(name,value(name))"
   ```
   Use plain field lists; nested `$type` queries return HTTP 400.

Never print the token.

## Operations

| Operation | MCP / mcporter | REST |
| :--- | :--- | :--- |
| `read` | `get_issue {issueId}` | `GET /api/issues/<ID>?fields=idReadable,summary,description,reporter(login),created,updated,customFields(name,value(name))` |
| `whoami` | `get_current_user` | `GET /api/users/me?fields=login` |
| `comments` | `get_issue_comments` | `GET /api/issues/<ID>/comments?fields=text,author(login),created` |
| `children` | `search_issues {query: "subtask of: <ID>"}`; trust `get_issue` → `linkedIssueCounts` for the count | `GET /api/issues?query=subtask of: <ID>&fields=idReadable,summary` |
| `parent` | `get_issue` → links of type `{{Y.subtask_link}}` | — |
| `search` | `search_issues {query}` (e.g. `project: {{Y.project}} <words>`) | `GET /api/issues?query=<q>&fields=idReadable,summary` |
| `list-epics` | `search_issues {query: "project: {{Y.project}} [Epic]"}` | same query over REST |
| `create` | `create_issue project={{Y.project}} summary=… description=… customFields='{…}'` | `POST /api/issues` |
| `edit` | `update_issue issueId=<ID> summary=… description=… customFields='{…}'` | `POST /api/issues/<ID>` |
| `comment` | `add_issue_comment` | `POST /api/issues/<ID>/comments {"text": …}` |
| `set-stage <stage>` | `update_issue issueId=<ID> customFields='{"{{Y.fields.stage.name}}":"<Y.stages.<stage>>"}'` | `POST /api/issues/<ID>` |
| `close-done` | `set-stage done` | — |
| `close-not-planned` | comment the reason (duplicates: `link_issues` linkType `{{Y.duplicate_link}}`, fallback `relates to`), then `set-stage done` — YouTrack usually has no "won't do" stage | — |
| `link-child` | `link_issues` linkType `{{Y.subtask_link}}` (target = subtask, issueToLink = epic) | — |
| `unassign` | `change_issue_assignee issueId=<ID>` (no login) | — |
| `read-adr` | `get_article articleId=<ADR id>` (when `adr.location: tracker`) | `GET /api/articles/<ID>?fields=idReadable,summary,content`; update `POST /api/articles/<ID> {"content": …}` |

## Fields

| Concept | Mapping |
| :--- | :--- |
| Type | `{{Y.fields.type.name}}` (default `{{Y.fields.type.default}}`) |
| Priority | `{{Y.fields.priority.name}}` (default `{{Y.fields.priority.default}}`) |
| Stage | `{{Y.fields.stage.name}}`; values in `{{Y.stages}}` |
| Extra | every field in `{{Y.fields.extra}}`, set to its default unless the user says otherwise |
| Epic | title `[Epic] <Code> — <Title>`; subtasks linked with `{{Y.subtask_link}}` |
| Assignee | never set when `{{tracker.keep_unassigned}}`; if YouTrack auto-assigns the creator, `unassign` at once |

## Facts to trust

- Link counts: trust `get_issue` → `linkedIssueCounts` (`subtask of: 1`, `parent for: N`). REST
  `subtaskOf` / `child` can read empty even when the link exists.
- Create result: check `createdIssue` (id + URL), `updatedFields`, and that `failedToUpdateFields` is empty.

## Stage moments

| Moment | Value |
| :--- | :--- |
| New ticket | `{{Y.stages.backlog}}` |
| Kickoff approved / epic proposal accepted | `{{Y.stages.in_progress}}` |
| PR opened, or every task ticked and final review starts (direct mode) | `{{Y.stages.review}}` |
| PR merged, or squash commit pushed (direct mode) | `{{Y.stages.done}}` |

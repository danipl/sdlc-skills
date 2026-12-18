# Tracker adapter — Linear

Used when `tracker.type: linear`. Implements the operations in `tracker-contract.md`.
Values: `L = tracker.linear` — `{{L.team}}` (team key, for example `ENG`), `{{L.workspace}}` (URL
slug), `{{L.mcp_server}}`, `{{L.token_env}}`.

## Ticket ids

Linear ids are `{{L.team}}-<n>` (`ENG-42`); `{{tracker.key_prefix}}` is the team key.
Link: `https://linear.app/{{L.workspace}}/issue/<ID>`.

## Tools (first that works)

1. **Linear MCP server** (`{{L.mcp_server}}`, official endpoint `https://mcp.linear.app/mcp`). Tools
   include `get_issue`, `list_issues`, `create_issue`, `update_issue`, `list_comments`,
   `create_comment`, `list_issue_statuses`, `list_issue_labels`, `list_teams`, `list_projects`.
   Descriptions and comments are Markdown.
2. **GraphQL API** `https://api.linear.app/graphql` with header `Authorization: ${{L.token_env}}`
   (a personal API key):
   ```bash
   curl -s https://api.linear.app/graphql -H "Content-Type: application/json" \
     -H "Authorization: $LINEAR_API_KEY" \
     --data '{"query":"query($id:String!){issue(id:$id){identifier title description state{name} parent{identifier} url}}","variables":{"id":"ENG-42"}}'
   ```

## Operations

| Operation | MCP | GraphQL |
| :--- | :--- | :--- |
| `read` | `get_issue` (id = `<ID>`) | `issue(id: "<ID>") { … creator { name } createdAt updatedAt }` |
| `whoami` | `get_user` with `me` | `viewer { name }` |
| `comments` | `list_comments` | `issue { comments { nodes { body user { name } createdAt } } }` |
| `children` | `list_issues` with `parentId` = the epic, or `get_issue` → children | `issue { children { nodes { identifier title state { name } } } }` |
| `parent` | `get_issue` → parent | `issue { parent { identifier } }` |
| `search` | `list_issues` with `query` and `team` | `issueSearch` / `searchIssues(term: …)` |
| `list-epics` | see "Epics" below | same |
| `create` | `create_issue` (team, title, description, labels, state, parentId, project) | `issueCreate(input: {…})` |
| `edit` | `update_issue` | `issueUpdate(id, input)` |
| `comment` | `create_comment` | `commentCreate(input: {issueId, body})` |
| `set-stage <stage>` | `update_issue` state = `{{L.states.<stage>}}` (names from `list_issue_statuses`) | `issueUpdate(input: {stateId})` |
| `close-done` | `set-stage done` | same |
| `close-not-planned` | comment the reason, then state `{{L.states.not_planned}}` (usually "Canceled"; duplicates: "Duplicate" state or a duplicate relation) | same |
| `link-child` | `update_issue` on the child with `parentId` = the epic | `issueUpdate(input: {parentId})` |
| `unassign` | `update_issue` assignee = null | `issueUpdate(input: {assigneeId: null})` |
| `read-adr` | ADRs as Linear documents (`adr.location: tracker`): the documents tool | — |

## Epics

`{{L.epic_mode}}` says what an epic is:
- `parent` (default): an issue with sub-issues. `list-epics`: issues with the `{{L.epic_label}}` label.
- `project`: a Linear project. `create` epic → create a project; `link-child` → set the issue's project;
  `children` → the project's issues; `list-epics` → `list_projects`.

## Fields

| Concept | Mapping |
| :--- | :--- |
| Type | label from `{{L.type_labels}}` (Linear has no issue types) |
| Stage | workflow state names in `{{L.states}}` (`backlog`, `in_progress`, `review`, `done`, `not_planned`) |
| Priority | `priority` 0–4 (0 none, 1 urgent, 2 high, 3 medium, 4 low); skip unless asked |
| Assignee | never set when `{{tracker.keep_unassigned}}` |

## Facts to trust

- With Linear's GitHub or GitLab integration on, a branch or PR that contains the id moves the issue
  automatically, and `Fixes <ID>` in a merged PR closes it. Still verify with `read` and run
  `close-done` when it did not happen.
- State names are per team: read them with `list_issue_statuses` before the first `set-stage`.

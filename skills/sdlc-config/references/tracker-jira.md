# Tracker adapter — Jira

Used when `tracker.type: jira`. Implements the operations in `tracker-contract.md`.
Values: `J = tracker.jira` — `{{J.site}}` (for example `https://acme.atlassian.net`), `{{J.project}}`
(project / space key, for example `PROJ`), `{{J.mcp_server}}`, `{{J.email_env}}`, `{{J.token_env}}`.

## Ticket ids

Jira keys are `{{J.project}}-<n>` (`PROJ-123`); `{{tracker.key_prefix}}` is the same project key.
Link: `{{J.site}}/browse/<ID>`.

## Tools (first that works)

1. **Atlassian Rovo MCP server** (`{{J.mcp_server}}`, usually `atlassian`). Jira tools include
   `getJiraIssue`, `searchJiraIssuesUsingJql`, `createJiraIssue`, `editJiraIssue`,
   `transitionJiraIssue`, `listJiraIssueTransitions`, `addOrEditJiraIssueComment`,
   `listJiraIssueComments`, `createJiraIssueLink`, `listJiraProjectIssueTypesMetadata`,
   `getJiraIssueTypeMetaWithFields`, `lookupJiraAccountId`. Only some tools load at connect time; find
   the others with the server's `discover` tool. Most tools need the Atlassian `cloudId`: get it once
   from the server's resources tool and reuse it.
2. **Atlassian CLI `acli`** (logged in with `acli jira auth login`):
   `acli jira workitem view <ID> --json`, `acli jira workitem create --project <P> --type <T> --summary … --description …`,
   `acli jira workitem edit --key <ID> …`, `acli jira workitem transition --key <ID> --status "<status>"`,
   `acli jira workitem comment create --key <ID> --body-file <file>`, `acli jira workitem search --jql "<jql>" --json`.
   Run `acli jira workitem <command> --help` before the first use: flags change between versions.
3. **REST API** with Basic auth (`${{J.email_env}}:${{J.token_env}}`, an API token from
   id.atlassian.com). Use API **v2** (`/rest/api/2/...`) so `description` and comment bodies are
   plain text (wiki markup); v3 needs Atlassian Document Format.

## Operations

| Operation | Rovo MCP | REST (`{{J.site}}/rest/api/2`) |
| :--- | :--- | :--- |
| `read` | `getJiraIssue` (fields: summary, description, issuetype, status, labels, assignee, parent, reporter, created, updated) | `GET /issue/<ID>?fields=summary,description,issuetype,status,labels,assignee,parent,reporter,created,updated` |
| `comments` | `listJiraIssueComments` | `GET /issue/<ID>/comment` |
| `whoami` | `atlassianUserInfo` | `GET /myself` → `accountId`, `displayName` (match the reporter by `accountId`) |
| `children` | `searchJiraIssuesUsingJql` with `parent = <ID>` | `GET /search?jql=parent=<ID>` |
| `parent` | `read` → `parent` field | same |
| `search` | `searchJiraIssuesUsingJql`: `project = {{J.project}} AND text ~ "<words>"` | `GET /search?jql=…` |
| `list-epics` | JQL `project = {{J.project}} AND issuetype = {{J.issue_types.epic}}` | same JQL |
| `create` | `createJiraIssue` (project, issue type, summary, description, labels, parent) | `POST /issue {"fields": {…}}` |
| `edit` | `editJiraIssue` | `PUT /issue/<ID>` |
| `comment` | `addOrEditJiraIssueComment` | `POST /issue/<ID>/comment {"body": …}` |
| `set-stage <stage>` | `listJiraIssueTransitions`, then `transitionJiraIssue` to the transition whose target status is `{{J.statuses.<stage>}}` | `GET` then `POST /issue/<ID>/transitions {"transition": {"id": …}}` |
| `close-done` | `set-stage done` (set the resolution when the transition screen asks for one) | same |
| `close-not-planned` | comment the reason, then the transition to `{{J.statuses.not_planned}}` (often "Won't Do" / "Cancelled"); duplicates: `createJiraIssueLink` type `Duplicate` first | same |
| `link-child` | `editJiraIssue` setting `parent` to the epic key (company- and team-managed projects); fall back to `createJiraIssueLink` type `{{J.epic_link_type}}` | `PUT /issue/<child> {"fields": {"parent": {"key": "<EPIC>"}}}` |
| `unassign` | `editJiraIssue` assignee = null | `PUT /issue/<ID>/assignee {"accountId": null}` |
| `read-adr` | ADRs in Confluence (`adr.location: tracker`): `getConfluencePage` | — |

## Fields

| Concept | Mapping |
| :--- | :--- |
| Type | `{{J.issue_types}}`: `feature` → Story, `bug` → Bug, `task` → Task, `epic` → Epic, `subtask` → Sub-task (names differ per site: check `listJiraProjectIssueTypesMetadata` once) |
| Epic → subtask | child issues of type Story / Task / Bug with `parent` = the epic. Use the Sub-task type only for a piece of one ticket |
| Stage | workflow status names in `{{J.statuses}}` (`backlog`, `in_progress`, `review`, `done`, `not_planned`) |
| Priority | `priority` field, default `{{J.priority_default}}` (skip when empty) |
| Labels | `labels` (no spaces) |
| Required custom fields | `{{J.required_fields}}`: set each on create (check `getJiraIssueTypeMetaWithFields` when a create fails) |
| Assignee | never set when `{{tracker.keep_unassigned}}` |

## Facts to trust

- Workflows differ per project. Never assume a transition exists: list the transitions first, and walk
  the shortest path when the target status is more than one step away.
- The `{{repo.closes_pattern}}` keyword does not close Jira issues: the skills close them with
  `close-done`. (Smart commits like `<ID> #done` work only when the site enables them.)
- A board column is a set of statuses: map stages to statuses, not to columns.

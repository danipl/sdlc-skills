# Tracker contract — what every tracker adapter provides

The sdlc skills never call a tracker directly. They name an **operation** from the table below, and
the adapter for `{{tracker.type}}` says how to run it:

| `tracker.type` | Adapter |
| :--- | :--- |
| `github` | `tracker-github.md` (GitHub Issues, `gh`) |
| `gitlab` | `tracker-gitlab.md` (GitLab Issues, `glab`) |
| `jira` | `tracker-jira.md` (Jira Cloud / Data Center: Atlassian MCP, `acli`, REST) |
| `linear` | `tracker-linear.md` (Linear: MCP, GraphQL API) |
| `youtrack` | `tracker-youtrack.md` (YouTrack: MCP, mcporter, REST) |
| `custom` | `tracker-custom.md` (any other board: commands written in `tracker.custom`) |
| `none` | No tracker. Tickets are free text from the user; skip tracker writes and say so in reports |

## Tool order (every adapter)

1. **An MCP server for the tracker** that the harness has loaded (name in `tracker.<type>.mcp_server`).
   Its tool names may differ from the ones in the adapter: match by purpose, and read the tool's input
   schema before the first write.
2. **The tracker's official CLI**, when installed and logged in.
3. **The REST / GraphQL API** with a token from the environment variable the adapter names.

Never print, log, or write a token. If no tool works, say which ones you tried and stop: do not guess
a ticket's content.

## Ticket ids

| Placeholder | Meaning |
| :--- | :--- |
| `<ID>` | the id as the user and the tracker write it (`CD-12`, `ENG-42`, `PROJ-7`) |
| `<id>` | `<ID>` lowercase (`cd-12`), used in branch and change names |
| `<n>` | the number only (`12`) |
| `<ID-URL>` | `{{tracker.issue_url}}` with `{ID}` / `{n}` filled in |

Jira, Linear, and YouTrack ids already carry the project / team key. GitHub and GitLab issues are
numbers (`#12`); the skills write them as `{{tracker.key_prefix}}-<n>` and accept `#<n>` from the user.

## Operations

| Operation | Input | Must return / do |
| :--- | :--- | :--- |
| `read` | id | title, body (Markdown), type, stage, labels, assignee, parent, URL; author and created date (the research gate's signals) |
| `comments` | id | comments with author and date |
| `children` | epic id | its subtasks: id, title, stage |
| `parent` | id | its epic / parent, or none |
| `search` | words | matching tickets (open and closed): id, title, stage |
| `list-epics` | — | every epic: id, title (used to pick a free epic code) |
| `create` | title, body, type, epic flag, parent | the new id and URL; fields from the config set; nobody assigned when `{{tracker.keep_unassigned}}` |
| `edit` | id, fields | updated title / body / labels / fields |
| `comment` | id, body | the comment is added |
| `set-stage` | id, stage | the ticket shows the stage (see below) |
| `close-done` | id | the ticket is in its final "done" state |
| `close-not-planned` | id, reason | the reason is commented, the ticket is closed without the work (duplicate: linked to the original) |
| `link-child` | epic id, child id | the child shows under the epic |
| `unassign` | id | nobody is assigned |
| `read-adr` | ADR id | the ADR text (only when `adr.location: tracker`) |
| `whoami` | — | the current user's login or name, in the same form `read` uses for the author (the research gate's signal S1). Optional: when missing, S1 is not checked |

After every write, run `read` and check the result (the "quality gate" in `sdlc-ticket-create`).

## Stages

The skills use four abstract stages. Each adapter maps them to the tracker's own concept (labels,
workflow status, transition, state):

| Stage | Moment |
| :--- | :--- |
| `backlog` | New ticket |
| `in_progress` | Kickoff approved / epic proposal accepted |
| `review` | PR opened, or every task ticked and final review starts (direct mode) |
| `done` | PR merged, or squash commit pushed (direct mode); also used by `close-done` |

When the tracker's workflow does not allow a direct move (for example Jira needs a transition path),
walk the shortest path of allowed transitions and say so in one line.

## Body format

Ticket bodies are Markdown. When the tracker stores another format (Jira REST v3 uses Atlassian
Document Format), the adapter says how to convert; prefer a tool that accepts Markdown.

# Tracker adapter — custom (any other board)

Used when `tracker.type: custom`: Azure Boards, Shortcut, ClickUp, Asana, Trello, Redmine, a Notion
database, or anything with a CLI, an API, or an MCP server.

The project writes, once, how to run each operation of `tracker-contract.md` in `tracker.custom`:

```yaml
tracker:
  type: custom
  key_prefix: "AB"
  issue_url: "https://dev.azure.com/acme/app/_workitems/edit/{n}"
  custom:
    name: "Azure Boards"
    # How the agent reaches it: an MCP server name, a CLI, or an API (with the token variable name).
    access: "az boards CLI (az login), or the azure-devops MCP server when loaded"
    # One line per operation: a command template, an MCP tool name, or plain words.
    # Placeholders: <ID> <n> <title> <body-file> <stage> <epic>.
    operations:
      read: "az boards work-item show --id <n> -o json"
      search: "az boards query --wiql \"SELECT [System.Id],[System.Title] FROM workitems WHERE [System.Title] CONTAINS '<words>'\""
      create: "az boards work-item create --type <type> --title \"<title>\" --description \"$(cat <body-file>)\""
      edit: "az boards work-item update --id <n> --fields ..."
      comment: "az boards work-item update --id <n> --discussion \"$(cat <body-file>)\""
      set-stage: "az boards work-item update --id <n> --state \"<state for stage>\""
      close-done: "set-stage done"
      close-not-planned: "comment the reason, then state Removed"
      link-child: "az boards work-item relation add --id <n> --relation-type parent --target-id <epic>"
      children: "az boards work-item relation show --id <epic>"
      whoami: "az ad signed-in-user show --query userPrincipalName -o tsv"   # optional
    stages: { backlog: "New", in_progress: "Active", review: "Resolved", done: "Closed", not_planned: "Removed" }
    types: { feature: "User Story", bug: "Bug", task: "Task", epic: "Epic" }
```

## How the skills use it

1. `read` should also return the author and the created date (the research gate uses them); when it
   does not, the gate treats those signals as not checked.
2. Run the operation as written. A missing operation means: say it is not configured, do the rest,
   and list the step for the user in the report.
3. Before the **first write** in a session, show the exact command you will run and its target, once.
4. Never invent commands for a tool you cannot see. If `access` cannot be reached, stop and say so.
5. After every write, run `read` and check the result.

`sdlc-config` fills `tracker.custom` with the user: it asks how they reach the board, checks the
tool's help or the MCP tool list, proposes one line per operation, and tests `read` and `search`
before writing the file.

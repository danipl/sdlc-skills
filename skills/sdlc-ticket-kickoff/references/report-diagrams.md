# Diagram rules for the kickoff report

Used by `sdlc-ticket-kickoff` (report section 1) and `sdlc-ticket-research`. Moved here from the
kickoff `SKILL.md` to keep it under 500 lines.

The diagram is **optional**. Add one only when a picture explains the change faster than the text.
When the Design Review is required, its code-path diagram (report section 4) is the diagram: do not
draw a second one here.

**Draw a diagram when** at least one is true:
- The change crosses layers or components (for example screen → API → service → database).
- Several roles interact across steps.
- State transitions change.

**Skip it when** the change is small or linear: one file or one layer, copy text, styling, config, a
simple bug fix, or a refactor with no behavior change. Do not write `N/A` for a skipped diagram.

**Pick the rendering:** `{{communication.diagram}}` decides. `visual`, `mermaid`, or `ascii` forces that
rendering (when the agent cannot do it, use ASCII and say so in one line). Any other value counts as
`auto`; say so in one line. `auto` or unset: pick from
what the current harness can show, and when you are not sure the chat draws Mermaid, use ASCII:
1. A visual / widget tool if available (with a one-line text summary in the report).
2. A fenced `mermaid` block if the chat renders Mermaid (`sequenceDiagram`, `stateDiagram-v2`, `flowchart`).
3. A plain ASCII diagram in a fenced `text` block for terminals or plain-text chats.

# Design Review — code paths, state machines, interfaces, SOLID, reuse

Used by `sdlc-ticket-kickoff` (Phase 4 and 5), `sdlc-epic-delivery` (Phase 3), and `sdlc-pr-review`.

The Design Review is the part of `design.md` that shows **how the code will change** before any code
is written: which code paths run, which state machines change, which interfaces are new or changed,
which design principles and patterns apply, and what already exists that the change can reuse. The
user reads it, gives feedback, and approves it. After implementation, `sdlc-pr-review` checks the
code against it.

## 1. When it is required

The full Design Review is **required** when at least one is true:

- The change crosses layers or components (for example screen → API → service → database).
- The change adds or changes an interface, a contract, or a public function that other code calls.
- The change adds or changes a state machine (states, transitions, or who triggers them).
- The change adds a new class, module, or service.

Otherwise (one file, copy text, styling, config, a simple bug fix, a refactor with no behavior
change) write one line instead of the sections:

```markdown
## Design Review
N/A — <one-line reason, for example "copy change in one screen, no code path or interface changes">.
```

Never skip a section silently. Inside a required review, a section that does not apply says
`N/A — <reason>`.

## 2. How to collect the facts

Use the Phase 3 analysis of kickoff (alignment and drift). Then read the code the change touches:
with CodeGraph when `.codegraph/` exists (callers, implementations, call paths), else grep and file
reads, with `{{layers}}` as the map. Every fact in the review names its evidence: a `file:line`, a
symbol, or "not checked". This analysis is read-only, so it is allowed before approval.

**Ticket decisions.** When the ticket has a `## Decisions` table, the `design.md` Decisions list
names each row the plan implements as `Ticket decision <n>`. A design choice that would contradict a
row is a critical decision (`confirmed_decision`), never a design default
([`ticket-decisions.md`](ticket-decisions.md)).

## 3. The sections (fixed headings in `design.md`)

Write them in this order, under one `## Design Review` heading.

### 3.1 Code paths

One diagram of the components and the calls the change touches. The diagram must work for a person
and for an agent that reads the file later:

- Write it as a fenced `mermaid` block (`flowchart` or `sequenceDiagram`): it is text, so any agent
  can read and diff it, whether or not its chat draws Mermaid. Do not use an image. How the diagram
  is shown in the chat is a separate choice (`{{communication.diagram}}`); the file is always Mermaid.
- Name each node with the real symbol and file: `A["OrderService.place (src/orders/service.ts)"]`. An
  agent must be able to find every node with one search.
- In a `flowchart`, put every node label in double quotes:
  `A["OrderService.place (src/orders/service.ts)"]`. Without quotes, `(`, `)`, `{`, or `}` in a label
  break the Mermaid parser and the diagram does not draw.
- Mark each node and edge: `NEW`, `CHANGED`, or nothing for unchanged code. Use `classDef new` and
  `classDef changed` in Mermaid.
- Show the main path, and each error path that the change adds or changes.

Under the diagram, list the paths in a fenced `text` block, one line each (`<n>. <path name>: A → B`),
so a terminal without Mermaid still shows them:

```text
1. Place order (happy path): OrderController.create → OrderService.place [CHANGED] → PaymentPort.charge [NEW] → OrderRepo.save
2. Payment refused: PaymentPort.charge [NEW] → OrderService.place [CHANGED] → returns PAYMENT_REFUSED
```

### 3.2 State machines

One row per state machine that is new or changed. A state machine is any value with a fixed set of
states and rules about how it moves between them (an enum with a `status` field, a reducer, a
workflow, a protocol). Write `N/A — no state machine is added or changed` when there are none.

```markdown
| State machine | Where | Status | States added / removed | Transitions added / removed / changed | Who reads it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Order status | `src/orders/status.ts:12` | Changed | + `PAYMENT_PENDING` | `NEW → PAYMENT_PENDING`, `PAYMENT_PENDING → PAID` | `OrderList`, `billing-worker` |
```

For each changed machine, add a `stateDiagram-v2` block with only the states and transitions near
the change, new ones marked with a note.

### 3.3 Interfaces and implementations

An interface here means any contract other code depends on: a language interface or protocol, an
abstract class, a public function signature, an API endpoint, a message, an event, or a schema.

First a table, one row per interface that is new, changed, or gets a new implementation:

```markdown
| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `PaymentPort` | `src/orders/ports.ts` | New | `StripePayment` (new), `FakePayment` (new, tests) | `OrderService.place` |
| `OrderRepo.save` | `src/orders/repo.ts:40` | Changed | `SqlOrderRepo` (changed) | 3 — `OrderService`, `ImportJob`, `AdminApi` |
```

Status is `New`, `Changed`, or `New implementation` (the interface stays the same, a new class
implements it). Then one heading and code block per row, with the heading
``#### `<Name>` (new | changed | new implementation)``, in the project's language:

- **New interface:** the full declaration, with a one-line comment for each member.
- **Changed interface:** a `diff` block with only the changed lines and a few lines around them.
- **New implementation:** the class declaration and the members it implements.

````markdown
#### `PaymentPort` (new)
```ts
export interface PaymentPort {
  /** Charges the order total. Never throws for a refused card: returns REFUSED. */
  charge(orderId: OrderId, amount: Money): Promise<ChargeResult>;
}
```

#### `OrderRepo.save` (changed)
```diff
- save(order: Order): Promise<void>;
+ save(order: Order, tx?: Transaction): Promise<void>;
```
````

A changed interface that other code outside this change uses is a `breaking_change` candidate (see
section 6). Say for each one whether it stays compatible, and how.

### 3.4 SOLID and patterns

**SOLID** is five design rules. Check each one against the new and changed code, not the whole
project:

| Rule | Short meaning |
| :--- | :--- |
| S — Single responsibility | One class or module has one reason to change |
| O — Open/closed | New behavior is added by new code, not by editing a long `if`/`switch` chain |
| L — Liskov substitution | Every implementation can replace its interface without surprising the caller |
| I — Interface segregation | No caller depends on methods it does not use |
| D — Dependency inversion | Business code depends on interfaces, not on concrete infrastructure |

```markdown
| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `OrderService` only orchestrates; charging moved to `PaymentPort` |
| O | Violation (justified) | `status.ts` gets a new `case`; see Decisions D3 |
| L | N/A — no new implementation of an existing interface | — |
```

The table has one row per rule, in the order S, O, L, I, D. Result is `Holds`, `Violation
(justified)`, or `N/A — <reason>`.

Then one line, `**Patterns:** <pattern — where — why it fits>; …`, for the patterns the change uses
(for example Adapter, Strategy, Repository, Observer, State). Write `**Patterns:** None` when the
change uses no named pattern. Do not add a pattern only to have one.

**Enforcement.** SOLID is the default. A `Violation` fails the design check (section 5) unless
`design.md` Decisions explains why it is kept, what the alternative costs, and when to fix it. Then
write `Violation (justified)` with a link to that decision.

### 3.5 Reuse

Before you add a new class, function, component, type, or pattern, search for an existing one that
does the same job. One row per new structure:

```markdown
| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `RetryOnConflict` helper | `src/shared/retry.ts` `withRetry` (grep "retry") | Reuse | Same backoff; add a `shouldRetry` option |
| `PaymentPort` | none (CodeGraph: no `*Port` for payments) | New | — |
```

Decision is `Reuse`, `Extend` (change the existing one a little), or `New`. Always say how you
searched, in brackets; write `none (<how you searched>)` when you found nothing. `New` when a candidate
exists needs a reason. Also name existing patterns of the project the change follows, for example
"follows the `*Port` + adapter layout of `src/shipping/`".

### 3.6 Blast radius

The blast radius is the set of code, tests, and users that the change can affect or break outside
the files it edits. It is not run by default. Write one of:

- `Not run — no trigger` when no trigger in section 4 fires.
- `Not run — recommended: <trigger>` when a trigger fires and the user has not chosen it yet.
- The result, after the user chooses **Blast radius** at the approval stop (section 7).

## 4. When to recommend the blast radius analysis

Recommend it when at least one trigger fires:

- A changed interface (section 3.3) has callers outside this change, or crosses a process boundary
  (API, message, event, schema, file format).
- A changed state machine (section 3.2) is read by code outside this change.
- The change touches a file in a `{{rules.paired_files}}` group, or code that a rule in
  `{{rules.invariants}}` protects.
- The change edits shared code: a module with more callers than the others in its layer, or one in a
  shared or common folder.
- A data migration, or a change to stored data shape.

The analysis, when run:

1. List the **direct dependents** of each changed interface, state machine, and shared module
   (CodeGraph callers or grep), with `file:line`.
2. List the **indirect dependents** one more level out, only where behavior can change.
3. List the **tests** that cover those dependents, and the dependents with no test.
4. List what is **outside this repository**: clients of an API or message, stored data, deploy order.
5. Give a **risk** for each area: `High` (breaks or changes behavior), `Medium` (needs a check),
   `Low` (compiles and behaves the same).
6. Propose **mitigations**: new tasks in `tasks.md` (a test, a compatibility shim, a deploy step), or
   an Open Question when the mitigation changes scope.

Write the result in section 3.6 in this fixed shape (it replaces the `Not run` line), then add the
mitigation tasks to `tasks.md`:

```markdown
| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `OrderRepo.save` | `ImportJob.run` (`src/import/job.ts:88`), `AdminApi.patch` (`src/admin/api.ts:41`) | `import.test.ts`; none for `AdminApi` | Medium | Task 2.4: test `AdminApi.patch` with no transaction |

**Outside this repository:** <API or message clients, stored data, deploy order — or None>.
```

Risk is `High`, `Medium`, or `Low`. A `High` or `Medium` row needs a mitigation. Tests says `none`
when no test covers the dependents.

## 5. Enforcement: the design check

The format is checked by a script, not only by reading. Kickoff Phase 4.3 and Phase 5.5, and
epic-delivery Phase 3, run it with the project rules check, on every round of the validation loop:

```bash
python3 -I <config>/scripts/design_check.py design openspec/changes/<change>/design.md
# after the user chose the blast radius analysis:
python3 -I <config>/scripts/design_check.py design openspec/changes/<change>/design.md --blast-radius done
```

`design.md` is an OpenSpec artifact, so `output_lint.py --kind artifact` also runs on it (writing
style). Fix every `ERROR`, then run both again. The design check fails when:

- the change is in scope of section 1 and `## Design Review` is missing or is `N/A`;
- a section of 3.1 to 3.6 is missing, out of order, or empty without `N/A — <reason>`; Code paths and
  SOLID can never be `N/A` in a required review;
- the code-path diagram is missing, names no real file, or marks nothing `NEW` / `CHANGED`; a
  `flowchart` node label has `(`, `)`, `{`, or `}` without double quotes; the plain-text path list is
  missing;
- a table does not have the exact columns shown in section 3;
- an interface in the table has no code block, or a code block has no row;
- a SOLID `Violation` has no justified decision;
- a `New` structure in the reuse table has a candidate and no reason, or a row does not say how you
  searched;
- the blast radius is not exactly one `Not run — …` line, or, after the analysis, the result table or
  the `**Outside this repository:**` line is missing, or a `High` / `Medium` row has no mitigation.

The script cannot check that a fact is true (that `OrderService.place` really calls
`PaymentPort.charge`). Every fact still needs its evidence (section 2), and `sdlc-pr-review` checks the
code against it (section 9).

Fix what you can yourself (missing evidence, missing code block). A fix that changes the design or
scope follows the validation loop of the skill: it becomes an Open Question with a Decision Brief.

## 6. Auto mode and critical decisions

See [`autonomy.md`](autonomy.md). In the Design Review:

- A changed interface or state machine that code or clients **outside this change** depend on, and
  that is not backward compatible, is critical (`breaking_change`). Auto mode stops for it at
  `plan.approve`.
- A justified SOLID violation is a design decision (gate `decision`). It is critical only when the
  options are close (`no_clear_recommendation`).
- Gate `design.blast_radius`: when a trigger in section 4 fires, auto mode runs the analysis without
  asking and writes `Auto: design.blast_radius → run — <trigger>`. With no trigger, it does not run.

## 7. The approval stop: feedback loop

The approval stop (kickoff Phase 5, epic-delivery Phase 3.3) is where the user reads the review and
changes it before approval. Every choice except **Proceed** comes back to the same stop:

```text
Report ──> Proceed ─────────────────────────────────────> implement
   │──> Refine / user edits the files ─> design check ──> Report
   │──> Clarify ─────────────────────────> update ──────> Report
   └──> Blast radius ─> add to design.md (+ tasks) ─────> Report
```

- **Refine:** the user names a section, for example "Interfaces: split `PaymentPort` into two" or
  "Reuse: use `withRetry`". Update that section and everything that depends on it (diagram, tasks),
  run the validation loop again, commit, and show the report again.
- **User edits:** the user may edit `design.md` directly. Read it again, run the validation loop, and
  say in one line what changed.
- **Blast radius:** run section 4, write the result in section 3.6, add mitigation tasks, run the
  validation loop, commit, and show the report again. Do not start the implementation after it: the
  result may change the user's decision.
- **Proceed:** only this answer starts the implementation.

## 8. In the chat report

The chat report shows the key design highlights directly and links to `design.md` for the full tables
and trade-offs. Copy the diagrams and interface code blocks into the chat so the user can decide
**Proceed**, **Refine**, or **Blast radius** without opening the file first. When a change touches
any critical decision category from [`autonomy.md`](autonomy.md) section 3 (or
`{{autonomy.critical_extra}}`), these diagrams and code blocks are **always** required in the chat
before approval — never replace them with prose or a file link alone.

The SOLID table, Reuse table, and full prose stay in `design.md`. Kickoff reports mark Design Review
as Required or Optional in the facts table; a missing or unknown marker defaults to Required. Omit the
whole chat report section only when Optional and it does not apply; do not write an `N/A` placeholder.
When the section is present, keep this shape and check it before sending, together with
`output_lint.py --kind report` (output standard, section 9):

```bash
python3 -I <config>/scripts/design_check.py report $SCRATCH/sdlc-ticket-kickoff-report.md
```

When the section is present, it fails when a bullet is missing or out of order, when `Interfaces` is
not `None` and the section has no interface code block (`#### \`Name\` (new | changed | new implementation)`), when the blast
radius value is not one of the three forms below, when a SOLID violation names no decision, or when
the blast radius is `Recommended` and the approval stop has no numbered `**Blast radius**` option.

```markdown
## 4. Design Review
Full detail: [design.md](<path>#design-review).

<the code-path diagram from 3.1, rendered as `{{communication.diagram}}` says (kickoff [`report-diagrams.md`](../../sdlc-ticket-kickoff/references/report-diagrams.md))>

<any `stateDiagram-v2` block from 3.2 when a state machine changes>

- **State machines:** <name — change, one line each> / None.
- **Interfaces:** <`Name` (New/Changed, compatible or breaking) — one line each> / None.
- **SOLID:** <all hold | violations: rule — one line each, with the decision>.
- **Patterns:** <pattern — where> / None.
- **Reuse:** <n> reused, <n> extended, <n> new.
- **Blast radius:** <Not run — no trigger | Recommended: <trigger> | Done: <n> High, <n> Medium risk areas>.

<each interface heading and code block from 3.3 when Interfaces is not None>
```

## 9. In the review (`sdlc-pr-review`)

The approved Design Review is part of the plan. Check the diff against it in both directions:

- Every new or changed interface in the diff is in section 3.3, with the same signature. A missing or
  different one is a BLOCKER when other code outside the change depends on it, else a SUGGESTION to
  update `design.md`.
- Every new or changed state machine in the diff is in section 3.2.
- The code-path diagram still matches the code: no new call between components that the plan does
  not show.
- No new SOLID violation without a justified decision.
- No new structure that duplicates one the reuse table chose to reuse.
- Each mitigation task from the blast radius is done.

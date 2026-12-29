import os

from helpers import CONFIG_SCRIPTS, RepoTestCase

SCRIPT = os.path.join(CONFIG_SCRIPTS, "design_check.py")

DESIGN = """\
# Design

## Context

Orders need a payment step.

## Design Review

### Code paths

```mermaid
flowchart LR
    A["OrderController.create (src/orders/controller.ts)"] --> B["OrderService.place (src/orders/service.ts) CHANGED"]
    B --> C["PaymentPort.charge (src/orders/ports.ts) NEW"]
```

```text
1. Place order: OrderController.create → OrderService.place [CHANGED] → PaymentPort.charge [NEW]
```

### State machines

| State machine | Where | Status | States added / removed | Transitions added / removed / changed | Who reads it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Order status | `src/orders/status.ts:12` | Changed | + `PAYMENT_PENDING` | `NEW → PAYMENT_PENDING` | `OrderList` |

```mermaid
stateDiagram-v2
    NEW --> PAYMENT_PENDING
```

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `PaymentPort` | `src/orders/ports.ts` | New | `StripePayment` (new) | `OrderService.place` |
| `OrderRepo.save` | `src/orders/repo.ts:40` | Changed | `SqlOrderRepo` (changed) | 3 |

#### `PaymentPort` (new)

```ts
export interface PaymentPort {
  charge(orderId: OrderId, amount: Money): Promise<ChargeResult>;
}
```

#### `OrderRepo.save` (changed)

```diff
- save(order: Order): Promise<void>;
+ save(order: Order, tx?: Transaction): Promise<void>;
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `OrderService` only orchestrates |
| O | Violation (justified) | new `case` in `status.ts`; see Decisions D3 |
| L | N/A — no new implementation of an existing interface | — |
| I | Holds | `PaymentPort` has one method |
| D | Holds | `OrderService` depends on `PaymentPort` |

**Patterns:** Adapter — `StripePayment` — keeps the payment SDK out of the service.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `PaymentPort` | none (CodeGraph search for payment ports) | New | — |
| retry helper | `withRetry` in `src/shared/retry.ts` (grep "retry") | Reuse | same backoff |

### Blast radius

Not run — recommended: `OrderRepo.save` has callers outside this change

## Decisions

D3: keep the `switch`.
"""

BLAST_DONE = """\
| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `OrderRepo.save` | `ImportJob.run` | none | Medium | Task 2.4: add a test |

**Outside this repository:** None.
"""

REPORT = """\
# Ticket Analysis: [PROJ-1] Pay orders

> **TL;DR** — NEEDS YOUR DECISION: plan written. **You need to:** choose an option.

## 4. Design Review
Full detail: [design.md](openspec/changes/proj-1-pay/design.md#design-review)

- **State machines:** Order status — adds `PAYMENT_PENDING`.
- **Interfaces:** `PaymentPort` (New), `OrderRepo.save` (Changed, compatible).
- **SOLID:** violations: O — kept, see Decisions D3.
- **Patterns:** Adapter — `StripePayment`.
- **Reuse:** 1 reused, 0 extended, 1 new.
- **Blast radius:** Recommended: `OrderRepo.save` has callers outside this change.

#### `PaymentPort` (new)
```ts
export interface PaymentPort {
  /** Charges the order total. */
  charge(orderId: OrderId, amount: Money): Promise<ChargeResult>;
}
```

## Awaiting Your Approval

1. **Proceed** — implement the plan.
2. **Refine** — request changes.
3. **Clarify** — answer the open questions.
4. **Blast radius** — analyze what the change can break, then show this report again. (Recommended)

**Recommendation:** Blast radius — `OrderRepo.save` has three callers.
"""


class DesignCheckTest(RepoTestCase):
    def check(self, mode, text, *extra):
        path = os.path.join(self.repo, "in.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return self.run_script(SCRIPT, mode, path, *extra)

    def assertPass(self, mode, text, *extra):
        code, out = self.check(mode, text, *extra)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.strip().splitlines()[-1], "RESULT PASS")

    def assertFail(self, mode, text, expected, *extra):
        code, out = self.check(mode, text, *extra)
        self.assertEqual(code, 1, out)
        self.assertIn(expected, out)

    def test_full_design_passes(self):
        self.assertPass("design", DESIGN)

    def test_na_design_passes(self):
        self.assertPass("design", "## Design Review\n\nN/A — copy change in one screen.\n")

    def test_missing_design_review(self):
        self.assertFail("design", "# Design\n", "missing '## Design Review'")

    def test_missing_section(self):
        text = DESIGN.replace("### Reuse\n", "### Reused things\n")
        self.assertFail("design", text, "missing section '### Reuse'")

    def test_code_paths_need_real_files_and_text_list(self):
        text = DESIGN.replace("(src/orders/controller.ts)", "").replace("(src/orders/service.ts)", "").replace("(src/orders/ports.ts)", "")
        self.assertFail("design", text, "name nodes with the real symbol and file")
        text = DESIGN.replace("```text\n1. Place order:", "```text\nPlace order:")
        self.assertFail("design", text, "plain-text path list")

    def test_code_paths_cannot_be_na(self):
        start = DESIGN.index("### Code paths")
        end = DESIGN.index("### State machines")
        text = DESIGN[:start] + "### Code paths\n\nN/A — small.\n\n" + DESIGN[end:]
        self.assertFail("design", text, "Code paths: cannot be N/A")

    def test_changed_state_machine_needs_diagram(self):
        text = DESIGN.replace("stateDiagram-v2", "flowchart LR")
        self.assertFail("design", text, "needs a 'stateDiagram-v2' block")

    def test_interface_without_code_block(self):
        start = DESIGN.index("#### `PaymentPort` (new)")
        end = DESIGN.index("#### `OrderRepo.save`")
        self.assertFail("design", DESIGN[:start] + DESIGN[end:], "'PaymentPort' has no '#### `PaymentPort` (new)'")

    def test_changed_interface_needs_diff(self):
        self.assertFail("design", DESIGN.replace("```diff", "```ts"), "needs a 'diff' block")

    def test_unjustified_solid_violation(self):
        text = DESIGN.replace("| O | Violation (justified) | new `case` in `status.ts`; see Decisions D3 |",
                              "| O | Violation | new `case` in `status.ts` |")
        self.assertFail("design", text, "unjustified violation of O")

    def test_solid_needs_all_rules_and_patterns(self):
        text = DESIGN.replace("| I | Holds | `PaymentPort` has one method |\n", "")
        self.assertFail("design", text, "one row per rule")
        self.assertFail("design", DESIGN.replace("**Patterns:**", "Patterns:"), "missing '**Patterns:**")

    def test_reuse_new_with_candidate_needs_reason(self):
        text = DESIGN.replace("| retry helper | `withRetry` in `src/shared/retry.ts` (grep \"retry\") | Reuse | same backoff |",
                              "| retry helper | `withRetry` in `src/shared/retry.ts` (grep \"retry\") | New | — |")
        self.assertFail("design", text, "'New' while a candidate exists needs a reason")

    def test_blast_radius_not_run_line(self):
        text = DESIGN.replace("Not run — recommended:", "Skipped:")
        self.assertFail("design", text, "write exactly one line")

    def test_blast_radius_done_requires_table(self):
        self.assertFail("design", DESIGN, "missing table '| Area |", "--blast-radius", "done")

    def test_blast_radius_done_passes(self):
        text = DESIGN.replace("Not run — recommended: `OrderRepo.save` has callers outside this change\n", BLAST_DONE)
        self.assertPass("design", text, "--blast-radius", "done")

    def test_blast_radius_medium_needs_mitigation(self):
        text = DESIGN.replace("Not run — recommended: `OrderRepo.save` has callers outside this change\n",
                              BLAST_DONE.replace("Task 2.4: add a test", "—"))
        self.assertFail("design", text, "a Medium risk needs a mitigation", "--blast-radius", "done")

    def test_blast_radius_done_needs_outside_line(self):
        text = DESIGN.replace("Not run — recommended: `OrderRepo.save` has callers outside this change\n",
                              BLAST_DONE.replace("**Outside this repository:** None.\n", ""))
        self.assertFail("design", text, "Outside this repository", "--blast-radius", "done")

    def test_report_passes(self):
        self.assertPass("report", REPORT)

    def test_report_na_passes(self):
        self.assertPass("report", "## 4. Design Review\nN/A — copy change.\n")

    def test_report_omitted_design_review_passes_when_optional(self):
        start = REPORT.index("## 4. Design Review")
        end = REPORT.index("## Awaiting Your Approval")
        text = REPORT[:start] + REPORT[end:]
        text = text.replace("## Awaiting Your Approval", "| Design Review | Optional |\n\n## Awaiting Your Approval")
        self.assertPass("report", text)

    def test_report_omitted_design_review_without_marker_fails(self):
        start = REPORT.index("## 4. Design Review")
        end = REPORT.index("## Awaiting Your Approval")
        self.assertFail("report", REPORT[:start] + REPORT[end:], "missing '## <n>. Design Review' section")

    def test_report_omitted_design_review_with_required_or_unknown_marker_fails(self):
        start = REPORT.index("## 4. Design Review")
        end = REPORT.index("## Awaiting Your Approval")
        for marker in ("Required", "Required / Optional"):
            with self.subTest(marker=marker):
                text = REPORT[:start] + REPORT[end:]
                text = text.replace("## Awaiting Your Approval", f"| Design Review | {marker} |\n\n## Awaiting Your Approval")
                self.assertFail("report", text, "missing '## <n>. Design Review' section")

    def test_report_present_design_review_retains_solid_gate(self):
        text = REPORT.replace("see Decisions D3", "kept")
        self.assertFail("report", text, "SOLID: name the decision")

    def test_report_missing_bullet(self):
        self.assertFail("report", REPORT.replace("- **Reuse:**", "- Reuse:"), "missing bullet '- **Reuse:** …'")

    def test_report_recommended_blast_radius_needs_option(self):
        text = REPORT.replace("4. **Blast radius** — analyze what the change can break, then show this report again. (Recommended)\n", "")
        self.assertFail("report", text, "must be an option at the approval stop")

    def test_report_blast_radius_value(self):
        self.assertFail("report", REPORT.replace("- **Blast radius:** Recommended:", "- **Blast radius:** Maybe:"),
                        "Blast radius must be")

    def test_report_interfaces_require_code_block(self):
        start = REPORT.index("#### `PaymentPort` (new)")
        end = REPORT.index("## Awaiting Your Approval")
        self.assertFail("report", REPORT[:start] + REPORT[end:], "include each interface heading")

    def test_report_interfaces_none_needs_no_code_block(self):
        start = REPORT.index("#### `PaymentPort` (new)")
        end = REPORT.index("## Awaiting Your Approval")
        text = (REPORT[:start] + REPORT[end:]).replace(
            "- **Interfaces:** `PaymentPort` (New), `OrderRepo.save` (Changed, compatible).",
            "- **Interfaces:** None.",
        )
        self.assertPass("report", text)

    def test_escaped_pipe_stays_in_cell(self):
        text = DESIGN.replace("| `OrderService.place` |\n| `OrderRepo.save`", "| `Foo \\| Bar` |\n| `OrderRepo.save`")
        self.assertIn("Foo \\| Bar", text)
        self.assertPass("design", text)

    def test_missing_file_fails_cleanly(self):
        code, out = self.run_script(SCRIPT, "design", os.path.join(self.repo, "missing.md"))
        self.assertEqual(code, 1, out)
        self.assertIn("ERROR 1: cannot read", out)
        self.assertNotIn("Traceback", out)

    def test_heading_inside_fence_is_ignored(self):
        text = DESIGN.replace("## Design Review\n", "## Design Review\n\n```markdown\n### Reuse\n```\n", 1)
        self.assertPass("design", text)

    def test_proposal_needs_blast_radius_option(self):
        design = os.path.join(self.repo, "design.md")
        with open(design, "w", encoding="utf-8") as fh:
            fh.write(DESIGN)
        report = "1. **Accept** — start.\n2. **Suggest changes** — edit.\n"
        code, out = self.check("proposal", report, design)
        self.assertEqual(code, 1, out)
        self.assertIn("needs a numbered '**Blast radius**' option", out)
        self.assertPass("proposal", report + "3. **Blast radius** — analyze.\n", design)

    def test_unquoted_label_with_brackets_fails(self):
        text = DESIGN.replace('A["OrderController.create (src/orders/controller.ts)"]',
                              "A[OrderController.create (src/orders/controller.ts)]")
        self.assertFail("design", text, "quote node labels that contain brackets or braces")
        text = DESIGN.replace('A["OrderController.create (src/orders/controller.ts)"]',
                              "A(OrderController.create {src})")
        self.assertFail("design", text, "quote node labels")

    def test_unquoted_label_without_brackets_passes(self):
        text = DESIGN.replace('A["OrderController.create (src/orders/controller.ts)"]',
                              "A[OrderController.create src/orders/controller.ts]")
        self.assertPass("design", text)

    def test_label_check_covers_every_flowchart(self):
        extra = '\n```mermaid\nflowchart LR\n    E[PaymentPort.charge (src/orders/ports.ts)] --> F\n```\n'
        text = DESIGN.replace("```text\n1. Place order:", extra + "\n```text\n1. Place order:")
        self.assertFail("design", text, "quote node labels")

    def test_edge_text_is_not_a_node_label(self):
        text = DESIGN.replace('    B --> C["PaymentPort.charge', '    B -- retry(backoff(2)) --> C["PaymentPort.charge')
        self.assertIn("retry(backoff(2))", text)
        self.assertPass("design", text)

    def test_asymmetric_shape_label_is_checked(self):
        text = DESIGN.replace('    B --> C["PaymentPort.charge', '    B --> D>OrderEvent (src/events.ts)]\n    B --> C["PaymentPort.charge')
        self.assertFail("design", text, "quote node labels")

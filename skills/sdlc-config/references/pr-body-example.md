# Worked example — a PR body for human and AI reviewers

This example shows the 6-section default PR body from [`integration.md`](integration.md)
("PR body"). It includes a Mermaid code-path flow, an interface `diff` block, and a blast radius
table, with zero SDLC workflow noise in prose.

The body between the lines below passes `output_lint.py --kind pr` with zero `ERROR` and zero
process-noise `WARN`.

---

## Summary
Adds idempotency-key support to `POST /orders` so retried requests return the original order instead
of creating duplicate charges. Requests without a key continue to behave as before.

## Why
When a mobile client times out during checkout and retries, the payment service creates a second
order and charges the customer twice. Reviewers need a clear contract for deduplication and retry
safety before approving.

## How
- Before: `OrderService.create` always inserted a new row and called `PaymentPort.charge`.
- After: When an `Idempotency-Key` header is present, `OrderService.create` looks up the key in
  `IdempotencyStore` before charging. A matching key returns the stored response with HTTP 200.
- Keys expire after 24 hours and are scoped per customer account.

## Design analysis

```mermaid
flowchart LR
    C["OrderController.create (src/orders/controller.ts)"] --> S["OrderService.create [CHANGED] (src/orders/service.ts)"]
    S --> I["IdempotencyStore.find [NEW] (src/orders/idempotency.ts)"]
    I -->|hit| R["Return stored order (HTTP 200)"]
    I -->|miss| P["PaymentPort.charge (src/payments/port.ts)"]
    P --> W["IdempotencyStore.save [NEW] (src/orders/idempotency.ts)"]

    classDef new fill:#d4edda,stroke:#28a745
    classDef changed fill:#fff3cd,stroke:#ffc107
    class I,W new
    class S changed
```

#### `OrderService.create` (changed)
```diff
- create(input: CreateOrderInput): Promise<Order>
+ create(input: CreateOrderInput, idempotencyKey?: string): Promise<Order>
```

**SOLID, patterns, and reuse:** Single responsibility and dependency inversion hold via the new
`IdempotencyStore` port; reuses the existing clock helper for 24-hour key expiry.
**Invariants & decisions:** Preserves the no-duplicate-charge invariant; scoped keys per customer
account (confirmed during design discussion) instead of globally.

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `OrderService.create` | `OrderController.create`, `ImportJob.run` | `order.service.test.ts`; none for `ImportJob` | Medium | Added optional parameter and unit test covering `ImportJob` without a key |

## Non-functional impact
- Compatibility: backward compatible because `idempotencyKey` is optional.
- Performance: adds 1 indexed lookup per request when the header is present.
- Security: keys are scoped to `customerId`, preventing cross-account replay.

## How to review & test
1. `src/orders/service.ts`: check key lookup and save ordering around `PaymentPort.charge`.
2. `src/orders/idempotency.ts`: verify TTL expiry and account scoping.
- Verified locally with concurrent retry tests outside CI.

Ticket: [PAY-42](https://github.com/example/payments/issues/42)
Closes #42
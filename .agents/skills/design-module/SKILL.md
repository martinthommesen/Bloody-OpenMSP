---
name: design-module
description: "Compare interfaces for one Blood module, including ownership, capabilities and failure paths."
---

# Design a module

Compare the typed caller contract, effects and failure paths for each candidate. Show who owns the transaction and how a rejected mutation is proved to leave persisted state unchanged.

Focus on a specific interface. During `$review-architecture` or `$reduce-coupling`, contribute the interface analysis to the ongoing work and reuse its scope and baseline. Show what a real caller would need to know before and after a change. During design discussion, present the recommendation in Codex chat with links to relevant code. Only change files for an implementation request.

## Shared vocabulary

Use these terms consistently when describing the design. Keep real identifiers and domain terms intact so readers can find the code.

- **Module** means a unit with an interface and implementation, at any scale from a function to a subsystem.
- **Interface** includes everything a caller must know, including invariants, ordering, errors, configuration and performance. A type signature captures only part of it.
- **Implementation** is the behavior and machinery behind the interface.
- **Depth** measures how much behavior a caller can use for what they must learn. A deep module hides meaningful complexity. A shallow module exposes almost as much complexity as it contains.
- **Seam** is a place where behavior can vary without editing the caller. A seam may be internal to a module.
- **Adapter** fulfills an interface at a seam, such as a Postgres implementation or an in-memory substitute.
- **Leverage** is the capability callers gain per obligation they take on.
- **Locality** describes how tightly changes, failures and verification concentrate in one place.

## Evaluate the design

Trace a representative caller and a failure case. Identify a concrete rule the caller must know, where it can go wrong and which test would detect it. Compare any proposal with keeping the current design.

**Deletion test.** Mentally remove the module. If ceremony disappears, consider removing the pass-through. If a rule spreads to callers, preserve the abstraction. For example, a wrapper that just forwards a request may add little. A similarly small wrapper that centralizes retries, deadlines and idempotency can carry substantial policy. Check compatibility obligations before recommending removal.

**Consolidation is a separate decision.** Show which obligations disappear, which changes become local and what coupling a merge adds. Keep pieces separate when they change independently. Line counts and method counts alone cannot establish depth.

**Test at the interface.** Favor observable outcomes and error behavior. Expose a dependency when callers genuinely need to supply it. Keep test-only seams private where possible. Production and test adapters can justify a seam if they exercise the same contract. An imagined second use alone is weak evidence.

For example, `calculateDiscount(cart)` can return an amount without mutating the cart. A payment operation still needs an observable effect. Check that a failed payment leaves the order in the right state and a retry cannot double-charge it.

## Choose the next step

- For dependency choices, test replacement or implementation, read [Deepening](DEEPENING.md). Apply its verification checks when editing.
- For competing interface designs, read [Design it twice](DESIGN-IT-TWICE.md).
- For a recommendation, cite the caller, explain the trade-off and name a check that could disprove the expected benefit. Recommend keeping the current design when the evidence favors it.

# Coordinate commands in the application

An operator submits a work item, loses the response and retries after a shift change. The provider must be able to recognize the original submission. A second approval cannot inherit the first approval's saved reply or create the work again.

[Decision 0001](0001-blood-module-boundaries.md) put transaction rules and access checks together. Checking a saved reply now requires current domain facts such as assignment periods, ticket audiences and upload expiry. Putting all those calls in the kernel made it depend on the domains that use it.

## Decision

The [storage adapter](../../adapters/database/transactions.blood) owns the database snapshot and commit. It calls the [application](../../application/command.blood) to coordinate the decisions on that snapshot.

1. [Authorization](../../application/authorization.blood) checks scope, active assignment, elevation and consistency. It passes the verified assignment to the [receipt code](../../kernel/receipts.blood). A handoff preserves the lookup key and changes the fingerprint. The second submission conflicts.
2. A matching [receipt](../../application/receipts.blood) goes through current access checks. A new [command](../../application/dispatch.blood) enters a domain once.
3. The kernel provides transactions, role and scope rules, receipt identity, history and storage primitives. Domains own record visibility and state transitions. The [store audit](../../application/store_audit.blood) combines history with domain checks for profiles, observations and comparison evidence.

Both paths work in the same Blood package. Exhaustive matches expose missing decisions at compile time. A plugin registry would move those failures to runtime without adding a provider dependency we need. The [layer check](../../.agents/skills/review-architecture/layers.blood) enforces call direction.

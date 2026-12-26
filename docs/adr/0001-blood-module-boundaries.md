# Keep one typed decision behind multiple adapters

[Decision 0004](0004-command-orchestration.md) updates the division of work between the kernel and the application.

A local operator, HTTP client and worker may request the same operational change. Each adapter owns its wire format, authentication and host effects. The kernel owns the transaction, access checks, idempotency and audit. A domain owns its terms, typed commands, allowed transitions and failure rules. Adapters must not implement a second transition policy.

Keep variable behavior behind the smallest useful Blood interface. Use a typed configuration record for settings that operators need to vary and a service with explicit capabilities for an external effect. Give every setting a documented default and a failure path for invalid input. Keep invariants such as tenant isolation outside configuration. Add a new interface when there is a concrete alternate provider or test boundary that warrants it.

The initial store uses a single local SQLite writer. This makes failure and replay observable through the same command boundary, with a known cost as partitions grow. Replacing the store must preserve the [transaction guarantees](../architecture.md) and [native verification](../verification.md). An in-memory test alone cannot demonstrate durability.

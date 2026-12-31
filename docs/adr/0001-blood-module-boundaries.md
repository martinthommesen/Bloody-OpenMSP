# Keep one typed decision behind multiple adapters

A local operator, HTTP client and worker can request the same change. Sharing the decision prevents an adapter from interpreting the same request differently. [Decision 0004](0004-command-orchestration.md) updates the division of work between the kernel and the application.

A single local SQLite writer makes failure and replay observable through the same [transaction](../architecture.md), at a cost as partitions grow. [Storage tests](../verification.md) can exercise reopening and contention that an in-memory model misses.

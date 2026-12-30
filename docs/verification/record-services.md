# Check service links and ticket visibility after transfer

A customer reports that a cold room is too warm. An operator opens a private ticket for the chiller. Both tickets affect the same service. A transfer must preserve both links even though the customer can see only one ticket.

Run the offline checks from the checkout root with the [pinned compiler](../toolchain.md).

```sh
blood test tests/postgres/service_transfer.blood tests/state/record_service_transfer.blood --engine native
```

## Establish the source

The [native scenario](../../tests/postgres/service_transfer.blood) creates a disposable v25 store. Through `IngestAssertions` it records one party, two customer-facing services, one resource and two relationships.

```text
Acme ── SUBSCRIBES_TO ──► Cold room ── REALIZED_BY ──► Chiller
```

The requester selects the cold room on `CreateWorkItem`. The operator gives the second ticket the same requester and `MSP_INTERNAL` visibility. The [impact calculation](../../domains/topology.blood) derives its service from the chiller. A request for the unsubscribed dispatch service must fail with 403. This refusal and the eight reads below must leave the [pinned source](source.md) unchanged.

| Caller | Expected reads |
| --- | --- |
| Acme requester | `ListPortalServices` returns only the cold room ID and name. `ListWorkItems` filtered by service returns the public ticket. `GetWorkItem` finds it by display key and returns 404 for the private ID. `GetServiceSubgraph` returns 403. |
| Acme operator | `GetServiceSubgraph` returns the three connected nodes and both directed edges. The same filtered ticket list returns both tickets in source order. |
| Requester from another company | The same actor name with a different company cannot list Acme tickets. The request returns 403. |

## Verify the restored view

The offline test rebuilds both owners from ordered rows and the journal. The [application command boundary](../../application/command.blood) rechecks authority for each read on the reconstructed company and provider directory. Compare the complete reply, including consistency and page counts, or the exact error. Reads must leave both partitions unchanged.

The [model](../../tests/state/record_service_transfer.blood) requires `Proved` over 8 states and 32 edges. Each action toggles the public ticket’s service link, the private ticket’s link or the company’s active status, or restores the original copy. Each changed link points at the other existing service. On these private copies, the [history check](../../application/store_audit.blood) must reject either altered ticket with 409. The model separately checks the effect on the eight reads. Redirecting just the private ticket changes the operator’s list while the requester’s answers stay the same. Suspension must deny every read, including the previously visible ticket.

## Exercise the PostgreSQL transfer

The [private Linux exercise](postgres-runner.md#exercise-the-private-database) uses a fresh transaction before the alarm seed. It stages the [verified source](../../adapters/database/postgres/transfer.blood), [restores both owners](../../adapters/database/postgres/readback.blood) and compares ordered records, lookups, journals and the eight answers. It redirects the private ticket only in memory. Closing the session rolls back the staged records and transfer header.

Before rollback, repeat both [ticket detail reads](record-work-detail.md) through the record adapter on the same transaction. The requester must see the public ticket and receive 404 for the hidden one. The other six reads run on the restored in-memory partitions.

The model uses simulated storage, one active company at setup, a fixed time and no saved replies or pending deliveries. It excludes SQL execution, concurrent changes and recovery across restart. This fixture supplies no service cutover or durability evidence.

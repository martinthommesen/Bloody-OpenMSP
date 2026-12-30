# Check ticket and alarm deliveries

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Use synthetic records only. Run these offline checks from the checkout root.

```sh
blood test tests/postgres/deliveries.blood --engine native
blood test tests/state/record_deliveries.blood --engine native
blood test tests/postgres/mixed_hubs.blood tests/state/record_mixed_hubs.blood --engine native
```

## Qualification limits

Use an empty, inactive target for [record-qualification/10](../adr/0006-record-storage.md). The sealed membership now covers all supported hubs in one list, so its address and binding have changed. Keep previous targets intact and start from a verified synthetic copy of the v25 source.

The [record adapter](../../adapters/database/postgres/deliveries.blood) accepts active TMF621 ticket and TMF642 alarm hubs. Together they may have **at most 128 hubs and 16 pending or sending jobs per company**. Import or alarm acknowledgement fails if the complete set would exceed the applicable limit. Retired routes, other topics including TMF638 and TMF639, team pages and service notices remain outside the comparison.

Count each pending or sending delivery separately. The local v25 queue can exceed 16 jobs. When an eligible ticket changes its [projected status](ticket-status-events.md#compare-the-visible-status), v25 now queues a status notification alongside the local work upsert for each unfiltered TMF621 subscription. Two such subscriptions add four jobs. An internal incident can trigger both events, so approve only receivers trusted with company records. Run [TransitionWorkItem](../reference/workspace.md#transitionworkitem) on v25. The record adapter rejects that command.

The encrypted company checkpoint holds the row ordinal, delivery ID, subscription ID, revision and due second for each active job. Import builds this list in source order. Changes retain the ordinal, and terminal jobs leave the list. The [offline comparison](record-order.md) rebuilds it from the complete records.

A claim checks the [complete hub selection](record-members.md) and fetches at most 16 due deliveries by tenant and ID. Supply the worker's approved `destinations`. A matching hub with no jobs is available, even though it cannot grant a lease. A stale subscription revision, URL or secret reference counts as unavailable. The first eligible job in source order wins, independently of the order of approvals. This experiment excludes unpinned `subscription_ids` claims and manual replay of dead letters. A fresh completion reads one delivery and its subscription. Every write holds the company checkpoint lock. Account for the full payload sizes and the time spent waiting for and holding that lock.

[ClaimDelivery](../reference/delivery.md#claimdelivery) rejects idempotency keys. Discard any provisional lease if the commit outcome is unknown. [CompleteDelivery](../reference/delivery.md#completedelivery) requires the current worker and lease before exclusive expiry. A saved keyed result replays only after current authorization and an exact request match. Keep leases out of diagnostics.

## Evidence

The [queue fixture](../../tests/postgres/deliveries.blood) registers a TMF642 hub and calls `IngestAlarm` with distinct fingerprints for one resource. The model and native scenarios rebuild the [alarm selections](../../adapters/database/postgres/verify_members.blood) and compare the raised alarms with the stored rows in order. The 16-job scenario also checks the journal, current records and each delivery's position among all rows.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Record deliveries](../../tests/state/record_deliveries.blood) | 8 states and 41 edges. Two workers handle two deliveries on one active hub. Each step compares the selected records with the full handler result, journal head and rebuilt queue. The path covers backoff, progress on the second job, expiry, replacement and success. Actions include discard, stale destination, suspension, late completion, keyed replay and a fresh fixture. | Other schedules, database isolation and durability, dispatch, receiver behavior and throughput |
| [MixedHubs](../../tests/state/record_mixed_hubs.blood) | Require exhaustive `Proved` for 32 states and 384 edges. Cross 2, 15, 16 and 17 active jobs with eight cases. Offer both peers, only the alarm peer, an idle ticket peer or a stale ticket peer. Complete a ticket job and retry the key with the same and changed input, try the wrong worker or the exact expiry instant, or acknowledge the alarm. Check order, exact replies, unchanged refusals and a shared 16-job limit. Admission rejects 17 before dispatch. | Other counts, schedules and destination fields, SQL and restart |
| [TicketAdmission](../../tests/state/record_mixed_hubs.blood) | Require exhaustive `Proved` for 6 states and 16 edges. Start with 12 or 13 jobs and add four. Replay the transition with the second ticket hub's status job pending, leased or complete. Only completion frees a slot. Reject 17 active jobs, admit 15 or 16 and compare the next approved claim with the full queue. | Other counts, filters, workers, expiry, SQL and receiver delivery |
| [HubLimit](../../tests/state/record_mixed_hubs.blood) | Require exhaustive `Proved` for 5 states and 25 edges. Select 0, 1, 127, 128 or 129 alternating ticket and alarm hubs without jobs. Admission and readback must agree on the combined limit. Preserve source order and the explicit empty count. | Other counts, physical membership storage and concurrent writers |

The [mixed fixture](../../tests/postgres/mixed_hubs.blood) creates a ticket and an alarm in a single v25 ingestion, then registers an idle ticket destination. Native checks follow both original payloads through a ticket claim and completion. The transaction check replays the completion, then changes the HTTP status under the same key. Both stores must reject the changed request with the same fault and preserve the saved outcome. With 15 other pending jobs, the ticket lease fills the queue. Reject another alarm delivery without changing the checkpoint, complete the ticket delivery and retry the same acknowledgement successfully.

The offline transition check starts with 12 or 13 active jobs. An operator moves `INC-1` from `OPEN` to `IN_PROGRESS`. Retry with the same key and require the same reply and an unchanged v25 snapshot. Reopen the verified source and check the saved receipt, two status notifications from the timeline and then two upserts from the work revision. The [queue check used during import](../../adapters/database/postgres/bootstrap.blood) must accept 16 jobs and reject 17 with 409. This check uses no PostgreSQL connection.

The [initial database trial](postgres-runner.md#exercise-the-private-database) imports both pending jobs, compares pinned claims with v25, refuses the wrong worker, acknowledges the alarm during the ticket lease and replays the keyed completion. Only the alarm hub should receive the acknowledgement. Compare the restored rows, journal, queue and receipts. Close without committing and check the empty target through a new connection. This trial does not cover recovery of a committed ticket lease or delivery to an external receiver.

The [native scenarios](../../tests/postgres/deliveries.blood) exercise the 16-job boundary, mixed origins, a damaged final slot and an exhausted attempt before another grant. The [private PostgreSQL comparison](../../tests/postgres/live.blood) also requires the [disposable fixture](postgres-runner.md#exercise-the-private-database). The [first claim](record-lease-recovery.md) commits on both stores. Run subsequent commands on a disposable v25 copy and compare them with the same commands in a provisional PostgreSQL transaction. Check the complete owner and saved replies, close without committing, then compare stored record digests across connections. The worker exercise sends no requests.

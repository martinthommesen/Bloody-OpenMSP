# Check the alarm delivery queue

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Use synthetic records only. Run these offline checks from the checkout root.

```sh
blood test tests/postgres/deliveries.blood --engine native
blood test tests/state/record_deliveries.blood --engine native
```

## Qualification limits

The [record adapter](../../adapters/database/postgres/deliveries.blood) accepts active TMF642 hubs only. A company can have **at most 16 pending or sending deliveries** in the experiment. Import or alarm acknowledgement fails if the complete set would exceed that limit. This protects every matched delivery in the originating transaction. The local v25 queue keeps its existing behavior.

The encrypted company checkpoint holds the row ordinal, delivery ID, subscription ID, revision and due second for each active job. Import builds this list in source order. Changes retain the ordinal, and terminal jobs leave the list. The [offline comparison](record-order.md) rebuilds it from the complete records.

A claim checks at most 128 active hubs and fetches at most 16 due deliveries by tenant and ID, including later candidates before granting the first eligible lease. Supply the worker's approved `destinations`. A stale subscription revision, URL or secret reference cannot authorize a claim. This experiment excludes unpinned `subscription_ids` claims, page and notice deliveries, route retirement and manual replay of dead letters. A fresh completion reads one delivery and its subscription. Every write holds the company checkpoint lock. Account for the full payload sizes and the time spent waiting for and holding that lock.

[ClaimDelivery](../reference/delivery.md#claimdelivery) rejects idempotency keys. Discard any provisional lease if the commit outcome is unknown. [CompleteDelivery](../reference/delivery.md#completedelivery) requires the current worker and lease before exclusive expiry. A saved keyed result replays only after current authorization and an exact request match. Keep leases out of diagnostics.

## Evidence

The [queue fixture](../../tests/postgres/deliveries.blood) registers a TMF642 hub and calls `IngestAlarm` with distinct fingerprints for one resource. The model and native scenarios rebuild the [alarm selections](../../adapters/database/postgres/verify_members.blood) and compare the raised alarms with the stored rows in order. The 16-job scenario also checks the journal, current records and each delivery's position among all rows.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Record deliveries](../../tests/state/record_deliveries.blood) | 8 states and 41 edges. Two workers handle two deliveries on one active hub. On success the model compares the projected and full replies, sequence, journal head and rebuilt queue. On rejection it checks matching fault status and code and an empty projected journal. Restart supplies a fresh fixture. The path covers backoff, progress on the second job, expiry, replacement and success. Actions include discard, stale destination, suspension, late completion, keyed replay and a fresh fixture. | Other schedules, database isolation and durability, dispatch, receiver behavior and throughput |

The [native scenarios](../../tests/postgres/deliveries.blood) exercise the 16-job boundary, mixed origins, a damaged final slot and an exhausted attempt before another grant. The [private PostgreSQL comparison](../../tests/postgres/live.blood) also requires the [disposable fixture](postgres-runner.md#exercise-the-private-database). The [first claim](record-lease-recovery.md) commits on both stores. Run subsequent commands on a disposable v25 copy and compare them with the same commands in a provisional PostgreSQL transaction. Check the complete owner and saved replies, close without committing, then compare stored record digests across connections. The worker exercise sends no requests.

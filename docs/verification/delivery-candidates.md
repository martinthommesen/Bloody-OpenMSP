# Check delivery selection on a worker poll

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Run both offline checks from the checkout root. Let Blood select the engine for the worker tests because the malformed status test uses `std.Tape`.

```sh
blood test tests/worker/delivery_candidates.blood
blood test tests/state/delivery_candidates.blood --engine native
```

[ClaimDelivery](../reference/delivery.md#claimdelivery) scans the loaded queue in storage order. It can skip copying delivered, cancelled and dead-letter rows and leases that expire after the current second. A sending lease becomes eligible for review at its expiry second. Every pending row stays in order because retirement can cancel it even before its next attempt or outside the worker's destinations.

An unreadable status stays in the [snapshot](../../domains/deliveries.blood). An earlier grant ends the poll. Reaching that status on a later poll returns 400 and discards provisional changes. The [worker tests](../../tests/worker/delivery_candidates.blood) also check that a missing subscription on an earlier pending row takes precedence and that a corrected retry publishes the cancellation and grant.

## Evidence and limits

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Delivery candidates](../../tests/state/delivery_candidates.blood) | Require `Proved` over 120 states and 1,080 edges. Vary five statuses, the attempt time one second before, at or one second after the poll, active or withdrawn subscription, selected or omitted destination and one or five attempts. Each case puts a due grant and then a missing status behind the first row. Check journal order, cancellation and expiry counts, the saved lease revision and eventual refusal without a write. | Longer queues, policy changes, concurrent workers, storage failures and network delivery |

The allocation test measures `std.perf.heap_bytes()` around `execute` on two already loaded queues. Each has three terminal deliveries and one unexpired lease. Raising each payload from 32 to 16,384 bytes must leave the idle poll's allocation no larger. This check excludes loading and saving the partition, elapsed time and throughput.

See [lease and subscription checks](provisioning.md#deliver-events-and-manage-subscriptions) for retries and completion. The [private PostgreSQL comparison](record-deliveries.md) loads every supported ticket and alarm hub for destination checks and only the due jobs for the shared claim logic.

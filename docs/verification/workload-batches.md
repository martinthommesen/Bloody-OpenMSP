# Select offers for one parallel batch

Use the [batch selector](../../adapters/qualification/batches.blood) when a mixed trial needs exclusive access to each participating company during dispatch and verification. It applies the [worker and class limits](workload-admission.md#choose-the-worker-count) and grants at most one intent per company, even for a single-company trial.

To exercise it in the [parallel pilot](workload-parallel.md), select a multi-company tier and 4 to 64 workers. The serial pilot bypasses the selector.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/qualification/batches.blood --engine native
blood test tests/state/qualification/batches.blood --engine native
```

## Coordinate a batch

1. Create a [mixed report](workload-report.md) and one `workload_admission(report,workers)?` before dispatch. Keep one coordinator in charge of admission, pending offers and results.
2. Supply the oldest unsettled offers that are due, up to `MAX_TRIAL_BATCH` (64). Maintain [release order](workloads.md#replay-an-offer), including lane order for simultaneous releases. Retain deferred offers at the front with their original due times. The coordinator must include earlier pending work. The selector cannot detect an omitted row outside its input.
3. Call `select_batch(mut gate,pending,now_us)?` with elapsed microseconds from the trial's monotonic origin. The result contains zero-based indices into the unchanged input, in ascending order. Empty input returns no work. Active workers, oversized input, altered slots, early offers, repeats, closed offers and incorrect ordering fail without changing admission.
4. Launch only the returned offers. Keep their indices and exact identities until the workers finish. Join every task and call `complete_offer(mut gate,slot)?` once per selected intent before selecting the next batch. Remove completed entries in descending index order or rebuild the pending list in its original order.
5. Keep unselected offers available for later batches. If the trial stops, submit `.Dropped` for definitively unsent work. Keep [all joined outcomes](workload-parallel.md#follow-a-due-offer), including those after a gap. Submit the original evidence to the [report](workload-report.md#account-for-one-interval) in release order. A reservation or worker release alone earns no credit.

## Preserve company order

An offer must be the first pending use of every company it touches. For [swarm reads and broadcasts](workload-swarm.md#prepare-the-incidents), include both the company hosting the master and the participant selected by `workload_swarm_peer`. In a single-company fixture these coincide. Even when a swarm waits for a provider worker or one company is already busy, later work on **either** company waits behind it. An unrelated quiet request or provider operation can still proceed within its allocation.

The selector validates the whole window first. It keeps at most 128 company ordinals and 64 candidate indices and checks the gate's existing completion markers directly. It does not walk the full schedule or copy the admission ledger.

## What the checks establish

The [SwarmBatches model](../../tests/state/qualification/batches.blood) requires a nonempty exhaustive `Proved` result over 12 states and 60 transitions. Use the first three seconds of Medium concentrated demand, seed 42, with eight workers. Switch between a swarm read and broadcast, introduce earlier work on the primary company, its peer or neither, and vary provider pressure. Check exact indices, protected work, company order, reverse completion and eventual drain of each fixed window.

The [native cases](../../tests/qualification/batches.blood) also cover pressure on a hot company, a single-company swarm, invalid tails, unfinished batches, simultaneous releases, the 64-offer boundary and generated mixed prefixes. Keep the Blood replay token on failure. These checks exclude scheduling beyond the supplied window, task execution, storage contention, recovery after process loss and measured throughput or latency.

# Verify a pilot reply while the store is busy

[Monitor checks](workload-telemetry.md) and [alarm and delivery checks](workload-worker.md) read the current directory and company in [one transaction](../../adapters/qualification/frame_run.blood). A write for another company in the same database can block that transaction from starting.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/qualification/snapshot_wait.blood --engine native
blood test tests/state/store_wait.blood --engine native
blood test tests/state/qualification/worker_result.blood --engine native
blood test tests/state/qualification/frame_run.blood --engine native
```

## Interpret the outcome

The [store opener](../../adapters/database/open.blood) can retry a busy open or `BEGIN` within the default one-second wait budget. Each refused connection closes before the pause. Once the read transaction begins, the observer samples the clock and reads both partitions. An error reading either partition or committing the read ends the check. The observer never repeats the measured command.

The [pilot](../../adapters/qualification/mixed.blood) records the wait in confirmation time. An exhausted wait returns `503 store_busy` to the observer's caller. The pilot retains the original attempt as unresolved and stops for missing evidence. A lease that expires during the wait also leaves the claim unresolved. Neither case permits the pilot to send the completion. Reconcile the stored backlog before assessing delivery totals.

## What the checks establish

The [native scenario](../../tests/qualification/snapshot_wait.blood) queues two alarms and claims one delivery on a simulated disk. A competing writer holds the store for the entire budget. A separate descriptor then releases SQLite's pending byte during the first four-millisecond sleep, once with time left on the lease and once across its expiry. Only the live claim verifies. The encrypted file must remain unchanged, with one delivery sending and one still pending. No second task or external receiver is needed.

The [StoreWait model](../../tests/state/store_wait.blood) requires an exhaustive `Proved` result for 91 states and 721 transitions. It checks the production delay calculation at zero through twelve pauses under seven clock conditions, including a frozen clock and the last nanosecond of the budget. The [worker](../../tests/state/qualification/worker_result.blood) and [monitor](../../tests/state/qualification/frame_run.blood) models check evidence against the acquired snapshot. These checks exclude host scheduling and I/O faults after `BEGIN`. The wait budget gives no end-to-end latency guarantee.

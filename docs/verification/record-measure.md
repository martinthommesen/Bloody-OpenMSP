# Compare alarm commands on the same fixture

Run the [private PostgreSQL exercise](postgres-runner.md#exercise-the-private-database) on Linux with `OPENMSP_TEST_MEASURE=1`. Only the fresh import runs the [comparison](../../tests/postgres/measure.blood). The ordinary exercise and the restart pass skip the workload.

The [fixture](../../tests/postgres/live.blood) imports three alarms and two work items from the v25 store. The first alarm still has version one. An earlier request to leave it unacknowledged saved a reply. The operator runs the first four cases. A worker runs the last two against an approved alarm subscription with no pending deliveries.

| Workload | Required outcome |
| --- | --- |
| `ListAlarmsPage` | The first two alarms, total three and next token `2` |
| `ListAlarmsFiltered` | Both alarms for the first work item, total two and no continuation |
| `GetAlarm` | The original first alarm |
| `AcknowledgeAlarmReplay` | The exact saved reply for the imported key |
| `ClaimDeliveryIdle` | Idle with no unavailable destinations or expired deliveries |
| `CompleteDeliveryRefused` | The same missing-delivery fault, status 404, for a report with a synthetic lease |

Each pair uses the same principal and request for [v25](../../adapters/database/transactions.blood) and [PostgreSQL](../../adapters/database/postgres/transactions.blood). Each interval covers one command, including connection setup and teardown, current authorization, encrypted storage access and response construction. The host monotonic clock measures elapsed microseconds rounded down. Business time stays fixed. Request preparation, reply comparison and state checks run outside the intervals.

## Read the evidence

Keep the raw report with the revision, Blood and database versions, invocation, host resources and other load. For each workload, trial zero warms both stores. Trials one through six alternate the first store, starting with v25. Compare `elapsed_us` within the same workload and trial across both orders. Each store has six measured observations per workload. Keep warmups separate.

Require `valid` before interpreting timing. A complete run has six warmup pairs and 36 measured pairs. The 14 refused calls include both warmup attempts and all 12 measured attempts in the completion control. A replay, idle poll or refused completion never counts as a new acknowledgement or delivery.

Each trial retains both readings, their order and whether the full replies matched. Object member order is immaterial. Array order, consistency data and all fault fields must agree. A zero `fault_status` means a returned reply. Unexpected outcomes, mismatches and nonadvancing clocks invalidate the run even during warmup. The report excludes bodies, fault messages, credentials and record identifiers.

At each workload boundary the comparison checks the source snapshot ID and the [stored record digests](../../tests/postgres/progress.blood) visible under all three company selections. If the next check fails, the comparison stops and marks the collected trials invalid. The digest covers `work.records`. The separate [scope exercise](record-scope.md) checks visibility of list members.

## Check the measurement logic without a database

```sh
blood test tests/postgres/measure.blood --engine native
blood test tests/state/record_measure.blood --engine native
```

The [finite model](../../tests/state/record_measure.blood) requires exhaustive `Proved` with 504 states and 7,056 edges. It checks store attribution, elapsed time, clock validity, expected outcomes and exact agreement for seven slots and two expectations, replay and refusal. Each call independently returns an original or changed reply, either of two distinct 404 faults, or an original reply with a frozen or backward clock. The native example checks reporting, redaction, incomplete schedules, changed state and unexpected matched refusals.

The model excludes database I/O and clock implementation. The live comparison is a small serial sample. It establishes no latency target, throughput, tail percentile or enterprise capacity. It excludes fresh mutations, successful delivery, outbound traffic, contention and restart timing.

# Compare alarms, deliveries and a linked ticket on the same fixture

Run the [private PostgreSQL exercise](postgres-runner.md#exercise-the-private-database) on Linux with `OPENMSP_TEST_MEASURE=1`. Only the fresh import runs the [comparison](../../tests/postgres/measure.blood). The ordinary exercise and the restart pass skip the workload.

The [fixture](../../tests/postgres/live.blood) imports Acme’s three alarms and two work items from the v25 store. It also imports a separate ticket for West. The table numbers the alarms in ingestion order. The first alarm still has version one. An earlier request to leave it unacknowledged saved a reply. The same operator runs the alarm cases and reads the linked ticket. A worker runs the two delivery cases against an approved alarm subscription with no pending deliveries.

| Workload | Required outcome |
| --- | --- |
| `ListAlarmsPage` | The first and second alarms in order, total three and next token `2` |
| `ListAlarmsFiltered` | The first and third alarms in order, both for the first work item, total two and no continuation |
| `GetAlarm` | The original first alarm |
| `AcknowledgeAlarmReplay` | The exact saved reply for the imported key |
| `ClaimDeliveryIdle` | Idle with no unavailable destinations or expired deliveries |
| `CompleteDeliveryRefused` | The same missing-delivery fault, status 404, for a report with a synthetic lease |
| `GetWorkItem` | The [ticket](record-work-detail.md) identified by the first alarm’s `work_item_id`, in the same tenant and with no audit seal |

Each pair uses the same principal and request for [v25](../../adapters/database/transactions.blood) and [PostgreSQL](../../adapters/database/postgres/transactions.blood). Each interval covers one command, including connection setup and teardown, current authorization, encrypted storage access and response construction. The host monotonic clock measures elapsed microseconds rounded down. Business time stays fixed. Request preparation, reply comparison and state checks run outside the intervals.

## Read the evidence

In the runner’s `OPENMSP_MEASURE` line, use `paired` for these timings. The separate [four-session exercise](record-competition.md) follows the pairs. Its `competition` intervals use nanoseconds and exclude connection setup from each individual transaction.

Keep the raw report with the revision, Blood and database versions, invocation, host resources and other load. For each workload, trial zero warms both stores. Trials one through six alternate the first store, starting with v25. Compare `elapsed_us` within the same workload and trial across both orders. Each store has six measured observations per workload. Keep warmups separate.

Require `valid` before interpreting timing. A complete run has seven warmup pairs and 42 measured pairs, or 98 calls across both stores. The 14 refused calls include both warmup attempts and all 12 measured attempts in the completion control. A replay, idle poll or refused completion never counts as a new acknowledgement or delivery.

The final workload sends only `tenant_id` and `id_or_display_key`, using the first alarm’s `work_item_id` as the key. This measures a direct ID lookup. The separate detail checks cover display keys and customer visibility. Earlier fixture checks can warm both stores before timing starts.

Each trial retains both readings, their order and whether the full replies matched. Object member order is immaterial. Array order, consistency data and all fault fields must agree. A zero `fault_status` means a returned reply. Unexpected outcomes, mismatches and nonadvancing clocks invalidate the run even during warmup. The report excludes bodies, fault messages, credentials and record identifiers. On a direct test run with `--show-output`, an invalid paired comparison emits `OPENMSP_PAIRED_FAILURE=` before the assertion fails. The runner publishes only a successful complete exercise.

For each list, the comparison checks both complete alarm documents against the original fixture for each store. Two stores can agree on the same wrong alarm or the same changed field. In that case the pair still has `matched` set to true, but both readings have `expected` set to false. The run records two unexpected calls for that pair and fails validation.

At each workload boundary the comparison checks the source snapshot ID and the [stored record digests](../../tests/postgres/progress.blood) visible under all three company selections. If the next check fails, the comparison stops and marks the collected trials invalid. The digest covers `work.records`. The separate [scope exercise](record-scope.md) checks visibility of list members.

## Check the measurement logic without a database

```sh
blood test tests/postgres/measure.blood --engine native
blood test tests/state/record_measure.blood --engine native
```

The [finite model](../../tests/state/record_measure.blood) requires exhaustive `Proved` with 756 states and 12,096 edges. It checks store attribution, elapsed time, clock validity, expected outcomes and exact agreement across seven slots for a replay, a refused completion and a ticket read. Each call independently returns an original or changed reply, either of two distinct 404 faults, or an original reply with a frozen or backward clock. The changed ticket has a different ID.

The model also checks the unfiltered page at each replay state and the filtered list at each refusal state. It tries two ways to change the second alarm, replacing its ID or changing only `probable_cause`.

The native examples check the linked read against a simulated local store, unchanged state, reporting, redaction, incomplete schedules and unexpected matched refusals. Two replies with the same wrong ticket, a different tenant, a missing ID or an audit seal fail the run even if they match. A difference in consistency data alone breaks agreement. Matching substitutions in the second alarm invalidate a complete run for either list.

The model excludes database I/O and clock implementation. The live comparison is a small serial sample. It establishes no latency target, throughput, tail percentile or enterprise capacity. It excludes fresh mutations, successful delivery, outbound traffic, contention and restart timing.

# Check independent company reads

Run the [private PostgreSQL exercise](postgres-runner.md#exercise-the-private-database) on Linux with `OPENMSP_TEST_MEASURE=1`. After the [serial comparison](record-measure.md), the fresh import runs one [four-task batch](../../tests/postgres/competition.blood) against the same frozen fixture. The report lists tasks in submission order.

| Job | Required reply |
| --- | --- |
| `AcmeFirst` | Acme’s `GetWorkItem` for `INC-1` |
| `WestFirst` | West’s different `GetWorkItem` for the same display key |
| `AcmeSecond` | Acme’s `GetWorkItem` for `INC-2` |
| `AcmePage` | Acme’s first two alarms from three, linked to those two tickets, with next token `2` |

The assigned provider operator reads Acme. West’s company operator uses a current ticket-backed elevation. Business time stays fixed. Each job must return status 200 and match its own complete serial v25 reply, including consistency and array order. The batch checks the v25 snapshot and [record digests](../../tests/postgres/progress.blood) for Acme, West and North before and after. Those digests cover `work.records`. The [scope check](record-scope.md) covers list membership separately.

The coordinator opens four sessions in sequence because connection checks need the process environment. Each task has exclusive use of one session. All four database process IDs must be distinct and positive. Each transaction checks that PostgreSQL enforces read-only mode and calls the [record command handler](../../adapters/database/postgres/transactions.blood). Workers never wait for one another. A 12-second task timeout requests cancellation and joins the workers before cleanup. A blocking library call can delay cancellation. The [client](../../adapters/database/postgres/client/connect.blood) also sets statement and transaction limits.

Read `valid`, `unchanged` and the four `matched` flags before interpreting times. The host monotonic clock measures these intervals in nanoseconds.

| Field | Interval |
| --- | --- |
| `total_ns` | From before opening the first session through closing the last |
| `open_ns` | From batch start through opening and preparing all four sessions in sequence |
| `close_ns` | From after the tasks join through cleanup of all four sessions |
| `jobs[].offset_ns` | From batch start to the job’s client-side scope check |
| `jobs[].elapsed_ns` | From the client’s scope check through `COMMIT`, including `BEGIN`, the backend ID, read-only status and cleared scope checks |

All three batch phases must have positive duration. The coordinator treats a zero start reading as missing. Frozen or reversed clock readings invalidate the batch. Each job may start exactly at `open_ns` and must finish by `total_ns - close_ns`. Check the offset first, then compare its positive elapsed time with the remaining interval. This avoids adding untrusted durations. The middle interval includes task scheduling, waiting and joining. Serial replies and state checks fall outside the batch. The report omits database process IDs, bodies, credentials and record keys.

`cross_company_overlap` records whether West’s transaction interval overlapped any Acme interval for positive time. After validating the intervals, compare the later start with the earlier end. Equal endpoints do not overlap. A frozen or reversed interval invalidates the batch and contributes no overlap to its failure report. A small pool can run the jobs serially and still pass. Overlapping client intervals can include waiting or preemption. A single batch cannot establish simultaneous execution inside PostgreSQL, fairness, throughput or tail latency.

## Inspect a failed comparison

During a direct native run with `--show-output`, the [fresh exercise](../../tests/postgres/live.blood) reports the timings it has collected. A failure before the first paired summary leaves no measurements.

| Outcome | Direct test output |
| --- | --- |
| The paired comparison returns invalid results | `OPENMSP_PAIRED_FAILURE=` with the [paired readings](record-measure.md). The concurrent batch does not start. |
| The batch returns an invalid report within the four-job limit | `OPENMSP_COMPETITION_FAILURE=` with all 49 pairs in `paired` and the returned `competition` report, up to four jobs. Check each status and match flag. A refused job keeps its duration and receives no credit. |
| The batch returns a fault before it produces a report | `OPENMSP_COMPETITION_FAILURE=` with `paired` alone. This includes connection setup errors and task timeouts. The test propagates the original fault. An oversized batch also fails with only the pairs. |
| Both comparisons pass | `OPENMSP_MEASURE=` with both reports. The [runner](postgres-runner.md#exercise-the-private-database) accepts only a passing child with this line and withholds the measurements until recovery and cleanup succeed. |

[Failure diagnostics](../../tests/postgres/measurement_output.blood) contain only the typed summaries. They omit reply bodies, error text, credentials and process or record identifiers. An unavailable output stream, a trap or process termination can prevent collection. A missing batch report says nothing about how many jobs finished.

## Check attribution without PostgreSQL

```sh
blood test tests/postgres/competition.blood tests/postgres/measurement_output.blood --engine native
blood test tests/state/record_competition.blood tests/state/record_measurement_output.blood --engine native
```

The native example uses an encrypted disposable v25 store on a simulated disk. It checks the serialized timing fields and rejects a reply from the other company, changed consistency and a refusal. A refused West read must leave one failure line with the prior pairs, status 403 and a false match. A setup fault retains the pairs without the private fault message.

The [finite model](../../tests/state/record_competition.blood) requires exhaustive `Proved` with 736 states and 19,136 transitions. It crosses four job positions, four interval arrangements and two durable-state outcomes with 23 cases. These include correct batches at ordinary times and at the maximum `u64` clock value, missing or extra jobs, wrong identities or replies, refusals and missing or reused backends. Timing cases cover both ends of the batch and the execution window, absent or backward readings, frozen clocks, a wrapped clock and overlapping setup and cleanup. The model checks the actual report calculation and recovery to valid inputs. It excludes task scheduling, host clock behavior, combinations of independent timing faults and database I/O.

The [output model](../../tests/state/record_measurement_output.blood) requires exhaustive `Proved` with nine states and 81 transitions. From each result try any result again, including success. The failed-query case also checks every result size the [record snapshot](../../tests/postgres/recovery.blood) can return. Zero rows and the 201st row fail the comparison, while 1 to 200 rows can be compared. With a fixed valid set of 49 pairs it checks the exact captured line and the returned error or success for a complete batch, a refused read, changed records, an extra job, a setup fault, timeout and all three database error classes. The model supplies those outcomes directly. It excludes database calls, actual task cancellation, process termination and the separate runner checks.

## Check a West commit while Acme is writing

The [private runner](postgres-runner.md#exercise-the-private-database) also checks a write on every fresh alarm fixture, even with timing disabled. The [live test](../../tests/postgres/live.blood) runs this check outside the measured intervals. A run without PostgreSQL skips it.

1. Acme’s assigned provider [stages an acknowledgement](../../tests/postgres/access.blood) and holds the company checkpoint. An unassigned provider must receive 403.
2. While that transaction stays open, West’s operator must commit [one note](record-note-recovery.md) against West’s `INC-1`. A new session must recover the note, one new journal entry and the saved reply before any retry. West must reach generation two with two receipts.
3. Another session must still see Acme’s original alarm and [skip the locked checkpoint](../../tests/postgres/progress.blood). The writer must see revision two, both provisional journal entries and the pending delivery. Closing it rolls back the acknowledgement. West’s record digest must change. Acme’s and North’s must match their earlier values. The runner checks the committed note again after restart and restore.

The [alarm model](../../tests/state/record_alarm.blood) covers rollback and replay in seven states and 30 transitions. The [note model](../../tests/state/record_note_recovery.blood) checks restored content and retries in two states and 12 transitions. Only the live test exercises these locks. One commit under a held lock establishes no latency target or fairness under sustained load.

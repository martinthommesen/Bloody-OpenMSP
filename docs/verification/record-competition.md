# Check independent company reads and writes

Run the [private PostgreSQL exercise](postgres-runner.md#exercise-the-private-database) on Linux with `OPENMSP_TEST_MEASURE=1`. After the [serial comparison](record-measure.md), the fresh import runs one [four-task batch](../../tests/postgres/competition.blood) against the same frozen fixture. The report lists tasks in submission order.

| Job | Required reply |
| --- | --- |
| `AcmeFirst` | Acme’s `GetWorkItem` for `INC-1` |
| `WestFirst` | West’s different `GetWorkItem` for the same display key |
| `AcmeSecond` | Acme’s `GetWorkItem` for `INC-2` |
| `AcmePage` | Acme’s first two alarms from three, linked to those two tickets, with next token `2` |

Before timing starts, the coordinator checks both complete alarm documents in the serial v25 page against the first two ingest results in order. A changed revision stops the batch even when both alarm IDs and ticket links match.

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

The native example uses an encrypted disposable v25 store on a simulated disk. It updates the second alarm without changing its ticket and checks that the serial reference fails without further changes to the store. It checks the serialized timing fields and rejects a reply from the other company, changed consistency and a refusal. A refused West read must leave one failure line with the prior pairs, status 403 and a false match. A setup fault retains the pairs without the private fault message.

The [paired model](record-measure.md#check-the-measurement-logic-without-a-database) exercises the shared alarm document comparison. The [finite model](../../tests/state/record_competition.blood) requires exhaustive `Proved` with 736 states and 19,136 transitions. It crosses four job positions, four interval arrangements and two durable-state outcomes with 23 cases. These include correct batches at ordinary times and at the maximum `u64` clock value, missing or extra jobs, wrong identities or replies, refusals and missing or reused backends. Timing cases cover both ends of the batch and the execution window, absent or backward readings, frozen clocks, a wrapped clock and overlapping setup and cleanup. The model checks the actual report calculation and recovery to valid inputs. It excludes task scheduling, host clock behavior, combinations of independent timing faults and database I/O.

The [output model](../../tests/state/record_measurement_output.blood) requires exhaustive `Proved` with nine states and 81 transitions. From each result try any result again, including success. The failed-query case also checks every result size the [record snapshot](../../tests/postgres/recovery.blood) can return. Zero rows and the 201st row fail the comparison, while 1 to 200 rows can be compared. With a fixed valid set of 49 pairs it checks the exact captured line and the returned error or success for a complete batch, a refused read, changed records, an extra job, a setup fault, timeout and all three database error classes. The model supplies those outcomes directly. It excludes database calls, actual task cancellation, process termination and the separate runner checks.

## Check a West commit while Acme is writing

The [private runner](postgres-runner.md#exercise-the-private-database) also checks a write on every fresh alarm fixture, even with timing disabled. The [live test](../../tests/postgres/live.blood) runs this check outside the measured intervals. A run without PostgreSQL skips it.

1. Acme’s assigned provider [stages an acknowledgement](../../tests/postgres/access.blood) and holds the company checkpoint. An unassigned provider must receive 403.
2. While that transaction stays open, West’s operator must commit [one note](record-note-recovery.md) against West’s `INC-1`. A new session must recover the note, one new journal entry and the saved reply before any retry. West must reach generation two with two receipts.
3. Another session must still see Acme’s original alarm and [skip the locked checkpoint](../../tests/postgres/progress.blood). The writer must see revision two, both provisional journal entries and the pending delivery. Closing it rolls back the acknowledgement. West’s record digest must change. Acme’s and North’s must match their earlier values. The runner checks the committed note again after restart and restore.

The [alarm model](../../tests/state/record_alarm.blood) covers rollback and replay in seven states and 30 transitions. The [note model](../../tests/state/record_note_recovery.blood) checks restored content and retries in two states and 12 transitions. Only the live test exercises these locks. One commit under a held lock establishes no latency target or fairness under sustained load.

## Commit both writes

Run this [two-writer exercise](../../tests/postgres/write_overlap.blood) **directly** on a separate empty cluster. The private recovery runner selects its own modes. Its success does not cover this trial.

From the checkout root, follow [the private lab setup](stage-lab.md) through the preflight and `require_layout` after restart. Keep the same Bash shell. Use a new unprivileged Linux x86-64 lab for each matching server and libpq pair, 17 and 18. Never use a working store. Leave every other exercise setting unset, even if its value would be empty.

```sh
writer_counts() {
    owner_psql qualification -At -c "
        SELECT (SELECT count(*) FROM work.source_snapshot),
               (SELECT count(*) FROM work.transfer_progress),
               (SELECT count(*) FROM work.members),
               count(DISTINCT tenant),
               coalesce(string_agg(revision::text, ',' ORDER BY revision)
                        FILTER (WHERE family='position'), '-'),
               count(*) FILTER (WHERE family='reply'),
               count(*) FILTER (WHERE family='alarm'),
               count(*) FILTER (WHERE family='delivery')
        FROM work.records"
}
initial=$(writer_counts)
test "$initial" = '0|0|0|0|-|0|0|0'
(
    unset OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES OPENMSP_TEST_STREAM
    unset OPENMSP_TEST_INVENTORY OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export OPENMSP_TEST_RECOVERY=overlap LD_LIBRARY_PATH="$CLIENT_LIB"
    export BLOOD_NO_VERDICT_CACHE=1 BLOOD_TOOLCHAIN_AUTO=0
    timeout 7200s blood test tests/postgres/live.blood --engine native --show-output
)
final=$(writer_counts)
test "$final" = '1|5|54|4|1,1,2,2|6|3|1'
```

Require exit 0, one `PostgreSQL overlapping writes verified.` line and one executed, passing native test with no failures, skips, refusals or cached verdicts. Both owner checks must succeed. The owner counts cover the header, progress rows, memberships, companies including the provider, ordered checkpoint generations, saved replies, alarms and deliveries. West’s tenant-internal note adds two [timeline memberships](record-timeline.md) to the [initial 52](record-scope.md). The restricted role checks the actual records and bindings. A run without a database profile can pass without exercising PostgreSQL.

1. The test imports four scopes and advances business time by two seconds. The [same-company control](progress.md) sets a 200 ms lock limit and requires a conflict, a refused commit and four unchanged scopes. The [client](../../adapters/database/postgres/client/protocol.blood) groups lock timeouts, serialization failures and deadlocks into one conflict result. This check does not identify an exact SQLSTATE or measure elapsed time.
2. Acme’s assigned provider stages an acknowledgement. West’s current ticket-backed operator stages an internal note against West’s `INC-1`. While both serializable transactions remain open, a third session must see the original records and the provider’s original alarm, read North’s empty alarm page and skip both visible, locked checkpoints.
3. West commits first. A fresh observer must recover the saved note, receipt and journal entry while Acme’s original alarm remains visible and its checkpoint stays locked. Acme must then commit **that same transaction**. A retry cannot satisfy either commit.
4. Before replay, fresh sessions check both replies, the complete partitions against v25 and the pending alarm delivery. West gains one journal entry and Acme gains two. Each gains one receipt and advances to generation two. The provider, North and [transfer evidence](record-completion.md) stay unchanged. The test then checks exact replay, changed requests and current access without further durable changes.

The test uses at most three concurrent sessions. The [client limits](postgres.md) still apply, including 10 seconds idle in a transaction and 30 seconds per transaction. The outer timeout also covers compilation. During the two-company sequence, any unexpected conflict, timeout, uncertain commit or cleanup error fails the trial. A failed second commit can leave West’s note durable. Preserve the private cluster and logs for diagnosis. Do not retry against that database or send a delivery. Follow [the lab shutdown procedure](stage-lab.md#stop-the-cluster) on success or failure.

### Why both tables are partitioned

On fresh Linux x86-64 clusters with the unpartitioned `record-qualification/11` schema, PostgreSQL 17.12 and 18.7 both canceled the second commit with a serialization failure. The two writers touched different companies. PostgreSQL can still track reads on the same index page or relation. Partitioning only records left a conflict on PostgreSQL 17.12, where both transactions held predicate locks on the same membership index pages.

With 16 hash partitions by tenant on **both** tables, the same two-company trial reached the expected counts and confirmed both commits on each server. The [layout check](postgres-runner.md#check-the-record-layout) guards the physical structure. Different companies can hash to the same partition. This exercise establishes one interleaving with these fixtures. It gives no bound on contention or throughput for other companies.

Check the counter boundaries and the [finite model](../../tests/state/record_write_overlap.blood) offline.

```sh
blood test tests/postgres/write_overlap.blood tests/state/record_write_overlap.blood tests/state/record_read_admission.blood --engine native
```

Require exhaustive `Proved` for `WriteOverlap` with 13 states and 169 transitions and for [profile admission](record-read-cycles.md#check-each-read-starts-clean). Each `WriteOverlap` state tries all nine ordered pairs of the initial, West-only and final snapshots against all three expected changes. The 13 cases include exact evidence, a changed provider or North, and separate substitutions of each writer’s generation, sequence, row count, receipt count and record digest. Any case can follow any other. The model checks the live comparison with synthetic counters and contents. Only the live trial exercises PostgreSQL, locks, physical visibility and commit outcomes. This one interleaving leaves simultaneous CPU execution, sustained fairness and performance unmeasured.

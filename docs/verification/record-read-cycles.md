# Compare fresh and reused PostgreSQL reads

The [serial comparison](../../tests/postgres/read_cycles.blood) asks how much connection setup and cleanup cost for four authorized reads on one fixed fixture. Both modes execute the same read-only commands against the private PostgreSQL store. A separate v25 read supplies the expected reply for each job. Before opening the shared connection, the [same check as the concurrent batch](record-competition.md) compares both complete alarm documents in that reference page with the original ingest results in order.

## Run on a fresh fixture

Use a disposable Linux x86-64 cluster with the [private exercise settings](postgres-runner.md#exercise-the-private-database). Install the [schema](../../adapters/database/postgres/schema.sql) in an empty `qualification` database. The [live test](../../tests/postgres/live.blood) imports synthetic data and commits other qualification work outside the timing intervals. Give each run a fresh cluster and leave existing stores intact.

Use the same unprivileged OS account for the server and test. Follow the [client checks](postgres.md#qualify-each-linux-pair-independently) for the private Unix socket on port 57543 and matching PostgreSQL and libpq versions. Set `SOCKET` to that absolute socket directory. Start from a clean shell without `PG` variables.

From the checkout root, run the [three temporary checks](postgres-runner.md#check-the-temporary-comparisons) in sequence on the empty target. Keep `OPENMSP_TEST_CYCLES` unset until the measured run.

An empty value or invalid UTF-8 in any of the eight settings stops selection before the test connects. With just the socket and user set, `live.blood` selects a fresh, write-capable trial. With all eight settings absent, it skips database work.

```sh
(
    set -eu
    unset OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES OPENMSP_TEST_STREAM
    unset OPENMSP_TEST_INVENTORY OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$(id -un)"
    export BLOOD_NO_VERDICT_CACHE=1 BLOOD_TOOLCHAIN_AUTO=0
    export OPENMSP_TEST_RECOVERY=timing-controls
    timeout 7200s blood test tests/postgres/read_controls.blood --engine native --show-output --format=compact --color=never || exit "$?"
    timeout 7200s blood test tests/postgres/assertion_controls.blood --engine native --show-output --format=compact --color=never || exit "$?"
    timeout 7200s blood test tests/postgres/command_controls.blood --engine native --show-output --format=compact --color=never || exit "$?"
)
```

**Stop before the measured run** unless all three commands exited 0 and each printed its own [test title, timing marker and uncached pass](postgres-runner.md#check-the-temporary-comparisons). A missing or unexpected line invalidates this trial.

On the same private cluster, select the measured fixture once.

```sh
(
    set -eu
    unset OPENMSP_TEST_RECOVERY OPENMSP_TEST_MEASURE OPENMSP_TEST_STREAM
    unset OPENMSP_TEST_INVENTORY OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$(id -un)"
    export BLOOD_NO_VERDICT_CACHE=1 BLOOD_TOOLCHAIN_AUTO=0
    OPENMSP_TEST_CYCLES=1 timeout 7200s blood test tests/postgres/live.blood --engine native --show-output --format=compact --color=never || exit "$?"
)
```

Require exit 0, one uncached pass without skips or refusals and one `OPENMSP_READ_CYCLES=` line. The paired runner’s `OPENMSP_MEASURE=` output stays separate. The cycle check runs only on the fresh fixture. Record the revision, hardware, system load and exact client and server versions alongside the report.

## Check fixture selection offline

Run the [profile checks](../../tests/state/record_profile.blood) with the native engine. They use an in-memory environment.

```sh
blood test tests/state/record_profile.blood tests/state/record_control_groups.blood --engine native
```

Require an exhaustive `Proved` verdict for `RecordProfile` over 256 states and 4,096 transitions. Each edit changes one setting among socket, user, recovery and measurement. It can unset the variable or supply a valid value, an empty value or invalid UTF-8.

The model checks four accepted combinations. With all settings absent, the database stays unselected. With both connection settings present, the default is the fresh trial. Setting only recovery to `reopen` selects the existing fixture. Setting only measurement to `1` selects the measured run. The model checks the mode and connection fields for each selection and requires status 400 for the other 252 combinations.

The model excludes the other selectors, host environment and database operations. Separate tests supply an empty value and invalid UTF-8 for each of the eight settings across all six fixtures. They also distinguish an absent option from an empty one when selecting a mode directly. The [timeout check](../../tests/postgres/rollback_timeout.blood) requires an explicit reopen and rejects empty recovery alongside cycles or measurement.

The [`AlarmControls` model](../../tests/state/record_control_groups.blood) requires exhaustive `Proved` across 28 states and 784 transitions. It crosses the three temporary files and `live.blood` with seven alarm modes. It checks [all six markers](postgres-runner.md#check-the-temporary-comparisons) and enables the seven extra read comparisons only for ordinary read controls. The durable test must reject both temporary modes with 400 before installation. The other five modes select no temporary comparisons. The model checks selection only. It excludes execution order, emitted output, timing, PostgreSQL and rollback.

## Check each read starts clean

Run the [generated checks](../../tests/postgres/renewal.blood) separately from the native proof. Blood uses the VM to vary the process ID.

```sh
blood test tests/postgres/renewal.blood
blood test tests/state/record_read_admission.blood --engine native
```

The [admission model](../../tests/state/record_read_admission.blood) requires exhaustive `Proved` across 224 states and 50,176 transitions. The recovery setting can be absent, `controls`, `timing-controls`, `reopen`, `overlap`, `file-install`, `file-reopen` or invalid. Measurement, cycles and streaming each have three choices. For each of those 216 combinations the model tries seven [inventory settings](inventory-recovery.md) and four [frozen alarm](checked-alarm.md) settings. Inventory can be absent, `install`, `read`, [`region-install`, `region-read`](inventory-region.md), empty or unknown. The trusted snapshot ID can be absent, valid, empty or malformed.

Fifteen of the 6,048 decisions succeed. Both controls modes select only the temporary alarm comparisons. A fresh run with no options, reopen, paired measurement and read cycles select the ordinary alarm exercise. [Overlapping writes](record-competition.md#commit-both-writes) use the same starting fixture on a separate fresh target. Only the stream option selects [stream recovery](record-stream.md). The two file modes select the [ticket attachment exercise](record-files.md). `install` and `read` select the 3,000-item inventory. `region-install` and `region-read` select the five-site region. A valid snapshot ID alone selects the frozen reader. Never combine modes.

The other eight states cross read-only mode with cleared company and directory settings. Only a read-only transaction with both scopes clear may [select the next company](../../adapters/database/postgres/read_cycle.blood). Each check can follow any other, including after rejection.

The model excludes native calls, the environment and physical connection reuse. The live cycle run sets synthetic session markers that survive a commit and requires both to disappear on the same backend. It also refuses renewal for a writing transaction and after a failed statement. An ordinary commit always ends the session's useful life. Close on any error and check the [client protocol](postgres.md) before retrying.

## Read the pairs

Use `calls` in order. Each round visits the same four [jobs](record-competition.md).

| Slot | Command and expected result |
| --- | --- |
| 1 | The assigned provider operator reads Acme’s `INC-1`. |
| 2 | West’s operator uses a ticket-backed elevation to read a different `INC-1`. |
| 3 | The provider operator reads Acme’s `INC-2`. |
| 4 | The operator lists Acme’s first two alarms with total three and continuation token `2`. |

Round 0 warms both modes, fresh first. Rounds 1 through 6 each contribute four measured pairs. Reuse goes first in odd rounds and fresh goes first in even rounds. A complete report contains 56 calls, including eight warmup calls. Keep the warmup observations separate when comparing the 24 measured pairs.

Each attempt starts a serializable, read-only transaction, checks for residual tenant and directory settings and invokes [current authorization](../../adapters/database/postgres/transactions.blood). Business time stays fixed. The reused connection must retain one positive backend ID distinct from each fresh connection. Each full reply must equal its v25 reference, including consistency and array order.

The host monotonic clock measures nanoseconds. Request preparation, result comparison and store checks fall outside these intervals.

| Field | What it measures |
| --- | --- |
| `calls[].open_ns` and `calls[].close_ns` | Opening and closing a fresh connection. Both are zero for a reused call. |
| `calls[].elapsed_ns` | The client’s scope check through confirmed commit, including the check for inherited settings. Reuse also includes `DISCARD ALL` and renewed identity checks before the next call. |
| Top-level `open_ns` and `close_ns` | Opening the single shared connection before warmup and closing it after the last attempt. |

For a fresh call, add its three intervals. Compare that cost with the corresponding reused call’s `elapsed_ns`. Report the shared connection costs separately and add them once when totaling the entire reused session, including warmup. These sums exclude idle gaps between calls. No speed threshold applies.

## Reject invalid evidence

Require `valid` and `unchanged`, `failure` equal to `None`, and status 200 with `matched` on every call. Every measured interval must advance. The first detected failure stops further reads. The collector retains the accepted prefix and any failing call in its expected slot, then closes the session. A database error during a command yields status 503. A close failure can invalidate a matched reply. The report omits bodies, diagnostics, credentials, record keys and backend IDs. Its line is limited to 16,384 bytes before the line feed.

If the reference page differs from the original alarms, the direct run reports `Store`, zero calls and `unchanged` set to false. It has no usable timings.

The comparison checks the v25 snapshot and [visible sealed records](../../tests/postgres/progress.blood) in all three company scopes before and after the run. The [scope exercise](record-scope.md) checks membership separately. This small serial comparison cannot establish throughput, tail latency, pooling safety or performance under contention.

## Check the collector without PostgreSQL

```sh
blood test tests/postgres/read_cycles.blood --engine native
blood test tests/state/record_read_cycles.blood --engine native
```

The native controls use a simulated v25 store, substitute Acme’s ticket for West’s and check redaction, refusal retention, changed state, excess calls and invalid shared connection intervals.

Require an exhaustive `Proved` verdict for the [model](../../tests/state/record_read_cycles.blood) with 840 states and 13,440 generated edges. Each of 56 positions can advance to the next position or select one of 15 cases. Cases cover valid clocks through maximum `u64`, missing or misattributed calls, wrong replies, refusals, missing or substituted backends, invalid timing boundaries and cleanup failure. Each case runs the collector against synthetic data and can return to a valid input. The model excludes combined defects, server execution, live clock behavior and actual session cleanup.

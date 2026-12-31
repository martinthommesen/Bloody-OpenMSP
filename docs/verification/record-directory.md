# Check provider directory reads

Run this trial when changing the [alarm transaction](../../adapters/database/postgres/transactions.blood), [directory query](../../adapters/database/postgres/directory_pair.blood) or [schema](../../adapters/database/postgres/schema.sql). The application continues to use its local store. The PostgreSQL qualification schema uses logical tenant scopes and row security on `work.records`. It has no physical tenant partitions to prune.

## Run both server versions

On an isolated Linux x86-64 host, use the [staged runner build](record-linux.md#exercise-the-private-database), its private package cache and sealed installations of PostgreSQL 17.12 and 18.7. Run as an unprivileged user from the checkout root. Substitute the absolute binary directories for these examples.

```sh
for bin in /opt/pgsql17/bin /opt/pgsql18/bin; do
  env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
    TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
    BLOOD_NO_VERDICT_CACHE=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
    timeout --kill-after=150s 2700s .agents/skills/bin/pgcheck "$bin" "$(id -un)" directory || break
done
```

Require exit 0, `PostgreSQL directory trial passed.` and the complete metric series for each installation. The [runner](../../.agents/skills/guide-setup/postgres_directory.blood) creates private directories, checks the local peer, role, grants and empty database, supplies `OPENMSP_TEST_DIRECTORY=1` only to the selected test and reopens the same data directory after shutdown. Never supply a socket or an existing store. This mode cannot take a restore target or `OPENMSP_TEST_MEASURE`. It inherits the alarm runner's signal handling, readiness checks, 480-second native stages, 2,400-second trial budget and [shutdown and retention rules](postgres-runner.md#if-the-runner-is-interrupted). A failed stage, missing output, cached result or unconfirmed cleanup invalidates the run. Keep any retained files private.

## Read the results

The [fixture](../../tests/postgres/directory_fixture.blood) creates two real encrypted settings records. Up to three bytes of JSON whitespace after each envelope bring the SQL values to exactly 16,384 and 16,385 bytes. The unrelated rows are fixed-size fillers. A separate company holds identical keys with different data. Selecting another company must hide those collisions.

| Output | Expected observation |
| --- | --- |
| `DIRECTORY_SETUP` | Incremental setup time in ns, first through the seed and negative controls, then for growth to 1,024 and 30,000 unrelated rows **per scope**. Each tier has as many company alarms as unrelated provider settings. |
| `DIRECTORY_READ` | Time inside the adapter including decoding. The paired query reads both provider keys. The larger record takes one further lookup for exactly the selected revision. Expect 1 and 2 queries. |
| `DIRECTORY_PLAN` | `EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF)` runs separately on the same SQL and parameters under the application role. Require two `records_pkey` scans for the pair, one for the fallback, one each for the provider schedule and company assignment. The [plan checks](../../tests/postgres/directory_plans.blood) match each tenant, family and row ID, one row and one loop per scan. PostgreSQL 18 can print `1.00` where 17 prints `1`. Only plan counts leave the child process. |
| `DIRECTORY_OPERATOR` | The authorized revision needs two additional queries. At revision 3 the schedule precheck refuses access before the assignment lookup. Counts exclude connection identity, `BEGIN`, scope selection, qualification, plan capture and transaction completion. |
| `DIRECTORY_FULL` and `DIRECTORY_ROLLBACK` | From before `BEGIN` through the largest checks, under 30 seconds with the server transaction limit still at 30s and individual statements at 15s. Time ends before rollback. A separate owner connection verifies zero records, members and source snapshots after rollback. |
| `DIRECTORY_EDIT` | An independent owner statement can change only the marked synthetic fixture. The original serializable transaction retains revision 2 for both settings and authorization, including the deferred read. Its later write conflicts and rolls back the extra probe. |
| `DIRECTORY_VERIFIED` | Both fresh and reopened readers see revision 3 for both settings and reject a stale fallback. The owner verifies exactly ten records, the fixture marker and no members after each run. |

These observations bound the tested query work. They do not predict latency on another host, cold-cache performance, peak capacity or logical restore. Rerun the [alarm recovery qualification](postgres-runner.md) separately after any adapter change.

## Check without a database

With all `OPENMSP_TEST_*` selectors unset, run:

```sh
blood test tests/postgres/directory_pair.blood tests/postgres/directory_fixture.blood tests/postgres/directory_live.blood tests/state/record_directory_pair.blood --engine native
```

The [model](../../tests/state/record_directory_pair.blood) compares the paired decoder with independent scalar reads across five checkpoint and eight settings cases. Require exhaustive `Proved`, 40 states and 520 transitions. Offline tests cover missing, malformed, misplaced and revised records. They cannot establish live plans, rollback or restart.

# Compare durable alarm updates

Use a disposable Linux x86-64 host and a private PostgreSQL 18.7 installation. The [staged runner](postgres-runner.md#exercise-the-private-database) creates its own source and restore directories. Keep the original database, keys and deployment out of this exercise. The application continues to use v25.

See the [measured results and per-pair observations](durable-update-results.md) for the two-query control and one-query repeat, including setup costs, order effects and limits on interpreting the timings.

## Run the comparison

Build the runner and populate the private package cache as described in the [Linux setup](record-linux.md#exercise-the-private-database). From the checkout root run:

```sh
env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
  LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 BLOOD_NO_VERDICT_CACHE=1 \
  BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
  .agents/skills/bin/pgcheck /opt/pgsql18/bin "$(id -un)" updates
```

Keep `OPENMSP_*` unset. The final `updates` argument selects the [update test](../../tests/postgres/update_trial.blood). The [read comparison](record-measure-evidence.md) uses a separate invocation with its own transaction counts. The [manual workflow](alarm-pair-workflow.md) runs that read comparison.

For local comparisons on a slower host, you can prepare the native code before starting the runner. Choose an empty, private, absolute `BLOOD_CACHE_DIR` outside the checkout. With this variable set, the read evidence and update modes use one subdirectory per test file so one compilation cannot displace the preceding selection. Allow space for five compiler stores. Leave the variable unset for the default compiler cache. Use the same preparation and job count on both sides of a comparison.

```sh
for test in temporary qualification live rollback_timeout update_trial; do
  env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
    LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 BLOOD_NO_VERDICT_CACHE=1 \
    BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" BLOOD_CACHE_DIR="${BLOOD_CACHE_DIR:?}/$test" \
    LD_LIBRARY_PATH=/opt/pgsql18/lib LIBRARY_PATH=/opt/pgsql18/lib \
    blood test "tests/postgres/$test.blood" --engine native --show-output || exit 1
done
```

Pass the parent `BLOOD_CACHE_DIR` to `env -i` when running `pgcheck`. Keep `LD_LIBRARY_PATH` and `LIBRARY_PATH` out of the runner environment. Preparation runs without a database and supplies no qualification evidence. The runner disables verdict reuse and requires the same live markers, deadlines, host thresholds and reconciliation with either cache setting.

The runner qualifies the fresh import, reopens the source, checks rollback after a real idle timeout and restores the logical dump. The owner must see the same inventory and the same sealed source header in each phase. Only then does the runner set `OPENMSP_TEST_RECOVERY=reopen` and `OPENMSP_TEST_UPDATES=1` together for one additional native test. It keeps the 480-second live-test limit within the 2,400-second trial limit. On this disposable restore alone, automatic vacuum and analysis are off to keep background transactions out of the comparison. Both WAL samples check the setting. Checksums, `fsync`, full-page writes, synchronous commit, the restricted login and serializable transactions remain required.

Require exit status zero, one canonical `OPENMSP_UPDATES=` line, the final alarm comparison marker and successful cleanup. The [runner](../../.agents/skills/guide-setup/try_postgres.blood) keeps child output private. Its [report checks](../../.agents/skills/guide-setup/postgres_updates.blood) compare the transfer seal with the owner's inventory, validate both host samples, account for the entire timing interval and reject incomplete, inconsistent or duplicated output. A missing result is an unsuccessful attempt. Keep rejected diagnostics separate from admitted pairs. Follow the [interruption procedure](record-linux.md#if-the-runner-is-interrupted) if shutdown or directory identity is uncertain.

## Interpret a pair

The [trial](../../tests/postgres/updates.blood) reconstructs the matching v25 data at a fixed business clock, verifies the recovered receipts and clears the first two deliveries on both sides. The local file has fresh randomized seals. The comparison checks decoded rows, receipt contents, memberships, journal order and hashes against the independently restored server. The original transfer header must remain unchanged.

Each `trial` from 0 through 41 supplies one unique key with seed `6450187 + trial`. Even trials acknowledge the same active alarm and odd trials release it. The business clock advances one second per pair. The first store follows v25, PostgreSQL, PostgreSQL, v25 in a repeating cycle. Discard the first six pairs for latency, retain them for accounting. The remaining 36 contain nine of each operation in each order. The data and caches carry forward within a run. Each command uses a new database handle or qualified connection.

Compare the same principal, operation, revision, key and input. `difference_ns` is PostgreSQL elapsed time minus v25 elapsed time. Positive means PostgreSQL took longer. `setup_ns` within each call measures through the first business-clock observation; it includes acquisition and the record path's connection and transaction setup. `allocated` counts cumulative calling-thread heap bytes. A fresh worker claims and completes each generated delivery on both stores against a synthetic 202 response outside the timed pair. The enclosing `interval_ns` includes this work and validation. The report gives fixture setup and final reconciliation separately. Compiler time, startup, recovery and cleanup are outside these three intervals.

For a successful run, require all of the following:

- Both complete command responses agree for each pair. Reopen and compare every saved result, final alarm, 42 receipts, 168 new journal entries and 42 distinct completed deliveries, including their event bodies and identities. No active delivery remains. Count committed, refused, timed-out, unresolved and failed attempts separately. Reject the run on a missing or mismatched outcome.
- Each of 42 pairs performs three PostgreSQL commands: the change, claim and completion. The 126 sessions each contribute startup, identity and explicit commits. The [collector](record-measure-evidence.md#postgresql-version-reconciliation-and-accounting) adds one visible session and three commits. Require **127 sessions, 381 commits and zero rollbacks**. Per pair, four audit records, a delivery, an ordinal and two receipt records account for eight inserts. Three checkpoints, an alarm and two delivery revisions account for six updates. Require **336 inserts and 252 updates**, no deletes and no other table changes.
- Require the [host thresholds](record-measure-evidence.md#gate-contract), complete I/O matrix and positive WAL bytes, writes and syncs. The block counters cover the qualification database. WAL covers the cluster and brackets the collectors. CPU, disk and memory observations cover the Linux host; process samples cover the postmaster. These counters cannot isolate the resource cost of one call or capture every backend's peak memory.

## Check the decisions without a server

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/state/durable_updates.blood tests/postgres/update_trial.blood --engine native
```

The [durable pair model](../../tests/state/durable_updates.blood) exhausts 840 states and 10,080 edges. It combines 42 slots, either store and ten conditions: success, refusal, timeout, uncertain outcome, other failure, stopped clock, invalid setup interval, result mismatch, reversed difference and incorrect order. It exercises the production pair validator and outcome counters. It excludes real clock behavior, live SQL, filesystem failures, concurrent writers, transport failures and external delivery.

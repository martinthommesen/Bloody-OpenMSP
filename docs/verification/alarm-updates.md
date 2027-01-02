# Compare durable alarm acknowledgements

**Keep v25.** PostgreSQL took longer in 21 of 36 matched writes with normal WAL initialization and 16 of 36 with sparse initialization. The median difference changed sign with call order in **both** runs. Reducing WAL initialization cost removed a large tail spike on this host, not enough evidence to select a production backend.

[Four later local trials](alarm-repeats.md) retain all 168 pairs and reverse the profile order in a second session. Their build, host and timings are reported separately.

## Results on 1 January 2027

Each profile ran six warm-up pairs then 36 measured pairs. All 42 new acknowledgements per store and profile matched through restart and restore: **0 refusals, 0 timeouts, 0 failed attempts** in both batches. Deliberate out-of-scope and conflicting retries ran separately. The [84 pairs](../../evidence/alarm-updates/pairs.csv) include warm-ups, seeds, order and both call times in µs. Positive differences mean PostgreSQL was slower.

| Profile | v25 p50 / p95 / p99 (ms) | PostgreSQL p50 / p95 / p99 (ms) | Paired median / sample SD (ms) | v25 first: median, PG slower | PG first: median, PG slower |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zero-fill | 21.296 / 29.718 / 32.604 | 22.710 / 28.699 / 106.048 | +1.562 / 16.089 | +3.021 ms, 13/18 | −0.526 ms, 8/18 |
| Sparse | 20.674 / 31.294 / 36.966 | 18.957 / 29.434 / 29.499 | −0.821 / 5.126 | −2.119 ms, 7/18 | +0.168 ms, 9/18 |

v25 had the lower median and maximum in the first run. PostgreSQL had the lower p95 in both runs and the lower median and maximum in the repeat. At pair 23 its latency fell from 106.048 to 25.039 ms. This is consistent with the measured drop in segment creation time, but the I/O counters cover the whole batch, not individual calls. Each profile ran once with zero-fill first; an order effect or host drift cannot be ruled out.

| Cost for 36 measured pairs unless noted | Zero-fill | Sparse |
| --- | ---: | ---: |
| PostgreSQL WAL insertion distance / SQL WAL (bytes) | 2,412,376 / 2,400,505 | 2,412,400 / 2,400,505 |
| WAL written (bytes) / syncs | 19,480,576 / 41 | 2,711,553 / 40 |
| Of that, WAL initialization (bytes / write + sync time) | 16,777,216 / 78.052 ms | 1 / 0.682 ms |
| Relation reads / writes (bytes) | 0 / 0 | 0 / 0 |
| SQL execution / caller CPU / caller run-queue wait (ms) | 149.049 / 879.325 / 1.106 | 123.045 / 906.371 / 1.358 |
| Host load1 before and after / CPU busy | 1.24 and 1.24 / 27.2% | 1.11 and 1.11 / 28.0% |
| Host input / output (KiB) | 0 / 38,372 | 0 / 22,408 |
| Process write bytes / peak RSS (KiB) | 16,371,712 / 39,152 | 16,371,712 / 39,228 |
| Fixture setup / whole runner (seconds) | 3.304 / 315.05 | 3.380 / 298.20 |

Both profiles recorded 36 sessions, 108 commits, 792 SQL calls, one poll at each boundary and no rollbacks, deadlocks, database conflicts or temporary files. The [existing control](record-measure.md) times reads, replay, an idle claim and a refusal. Its historical 34/36 slower pairs and roughly +52.6 ms on a busy host are not a baseline for new writes.

## Reproduce locally

Use the [sealed builds](../toolchain.md#validate-a-sealed-postgresql-toolchain) and [private runner](postgres-runner.md#exercise-the-private-database). While building 18.7, after `make install` and **before** sealing its prefix, run `make -C contrib/pg_stat_statements install` in the same pinned source tree. Use only a trusted prefix. The disposable server loads that module. Run the ordinary 17.12 to 18.7 and 18.7 to 18.7 recovery checks first. Leave all database selectors unset.

From the checkout root, set `PG18` to the absolute 18.7 prefix and use the same private package cache used to build `pgcheck`. Run the profiles **serially** on an otherwise quiet host:

```sh
umask 077
for profile in updates updates-sparse; do
  df -B1 . /tmp
  env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
    TMPDIR=/tmp LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 BLOOD_NO_VERDICT_CACHE=1 \
    BLOOD_JOBS=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
    /usr/bin/time -v .agents/skills/bin/pgcheck "$PG18/bin" "$(id -un)" "$profile" || exit 1
done
```

Require exit zero and the terminal `PostgreSQL updates passed` marker for each profile. Retain each single `OPENMSP_UPDATES=` line with its profile. The runner checks a new source, an orderly restart and a logical restore to another new cluster. It only publishes timings after both clusters have stopped and cleanup has succeeded. On uncertainty follow [interrupted runner recovery](postgres-runner.md#if-the-runner-is-interrupted); never reuse the fixture.

Two development pilots showed a tail spike at pair 23 and about 16 MiB more WAL written than inserted. To isolate the cost of creating a 16 MiB WAL segment, both profiles enable `track_wal_io_timing` and measure the `wal/init` rows of `pg_stat_io`. `updates` uses normal zero-fill; `updates-sparse` changes **only** `wal_init_zero` to `off`. [PostgreSQL writes the last byte instead of the whole segment and still syncs it](https://github.com/postgres/postgres/blob/REL_18_7/src/backend/access/transam/xlog.c#L3242-L3305). That can defer space allocation and failure on a full disk. This is not advice to change a live server.

Both profiles must observe **positive `wal/init` bytes in the measured batch**. If no segment was initialized, the runner rejects the entire attempt at `Fresh / Live` and withholds timings. Count that as a rejected run, not a zero-cost initialization. Do not force an extra write or replace a pair. The pinned runs above recorded 16,777,216 and 1 byte respectively.

## What is paired

The [native fixture](../../tests/postgres/update_live.blood) uses 42 companies with one version-one disk alarm (13,000-byte cause), a linked work item and a TMF642 subscription each, plus an empty directory entry. One import establishes identical logical data. At fixed business time (1,800,000,000 Unix seconds), an operator with the same tenant, actor, expected version and new key on both sides acknowledges each alarm once. No timed command is a replay. Encryption randomness is not seeded.

All commands run serially; no competing workload, cache flush or connection reuse. Both paths open, authorize, commit and close inside the host monotonic interval. The [v25 writer](../../adapters/database/open.blood) uses `BEGIN IMMEDIATE` and the default rollback journal. PostgreSQL uses a private Unix socket, peer authentication, a restricted role, serializable transactions, checksums, `fsync`, full-page writes and synchronous commit. Neither path relaxes its commit guarantees to reduce latency.

Index `i` in the receipt is the pair ID: seed `64500+i`, v25 first on even IDs, record first on odd IDs. Discard IDs 0 to 5 from latency statistics, not from validation. IDs 6 to 41 are warm-cache trials, 18 of each order. `delta_us = record_us − v25_us`; **positive means PostgreSQL was slower**. Compare only within a pair. The other companies' individual updates accumulate in the same order on both stores.

Reconciliation checks the entire reply and durable partition, including ordered rows, journal chain, active jobs and receipt contents, **before** retrying keys. Every retry must return the original answer, with one pending delivery and no second transition. Reusing a key with changed input and crossing company scope must fail without changing state. Recovery reconstructs the local reference, checks it against the reopened and restored stores and independently compares the administrator's inventory and sealed source digest. The two-delivery idle-timeout control runs in ordinary recovery, not on this 42-delivery fixture.

A call taking at least 30 seconds counts as a timeout by elapsed budget. Below that threshold a 4xx counts as a refusal. Other errors, unusable clocks and mismatched successful replies count as failures. One native case has 180 seconds for the full phase inside the 480-second build and execution limit. Database timeouts and the individual call threshold are unchanged.

If timing finishes and reconciliation then finds a missing receipt, look for the failed phase and stage followed by `Attempted pairs=42 refusals=0 timeouts=0 failures=0 rejected_runs=1`. The first four fields count timed work. The last counts the rejected run, including all its observations. A failed warm-up batch records six attempts. Reopen and restore reuse the original counts because neither times another pair. Keep the rejection in run totals. No timings qualify from a rejected run.

The runner can recover counts only when the fresh child returns one complete count marker. A stop before that point, a truncated result or an ambiguous marker can leave counts unknown. Report unknown counts separately from zero.

## Admission and collector checks

The two [archived comparisons](https://github.com/martinthommesen/Bloody-OpenMSP/blob/00f429d62b1fdeff2c5505416893321729586a62/handoff/sources.tsv) are siblings, not cumulative patches. Compare `63106e8f` to `03731d74` for session work, the statistics barrier and PostgreSQL 18 I/O; `63106e8f` to `9daf9079` for bounded post-build load admission. This local port uses the existing `SessionWork` boundary and sealed runner. It does not run the archived workflow. Builds and checkout are separate from local admission. The runner allows up to 450 seconds of settling (480 less 30 reserved), requires load1 ≤ 2.00, ≥ 1 GiB memory available and ≥ 1 GiB free on both filesystems, and rechecks before publication. The measured loop also requires nondecreasing CPU counters, positive idle time and ≤ 50% busy CPU.

The [collector](../../tests/postgres/update_counters.blood) uses one read-only observer. Before each sample it clears cached statistics, waits for all other sessions in the database to exit (100 polls at most, 10 ms between polls) and clears again. The three samples check actual protocol work including three barrier queries per successful poll. One identity-only connection outside the timed loop must advance `pg_stat_database` by **one session and two commits**. The client sends one identity query; PostgreSQL also commits the [startup transaction](https://github.com/postgres/postgres/blob/REL_18_7/src/backend/utils/init/postinit.c#L1236). With the explicit update, 36 new sessions must advance commits by **108**, not 72. No rollback, deadlock, database conflict or temporary file may appear in the measured interval. Do not copy the old read-only workload's expected totals.

The server hashes normalized SQL for the application role; the collector hashes the ordered `SHA256(query):calls/36` strings joined with `|`. It excludes the observer's statistics and sleep calls. The accepted shape is 12 normalized statements, 22 calls per update and 792 calls total. The [I/O check](../../tests/postgres/update_counters.blood) pins the sorted 79 `(backend, object, context)` keys and eight operation-presence bits from `pg_stat_io`, not guessed zeros for unsupported operations. These are the SHA-256 values on the measured build:

| Input | SHA-256 |
| --- | --- |
| [Fresh qualification](../../tests/postgres/qualification.blood) | `427450b1a09d08f7e474467fb32e511e62ea90bbf0f708322841fad93e368c5c` |
| [Control SQL](../../tests/postgres/qualification_control_sql.blood) | `7ec7788751cd2f3aefa2a83d6ebe5d1a525edf3784ad04dadf47258f420eacb7` |
| Observed update SQL and counts | `4f85b3ccaa1ec4e6c1ad2547d480180091c8a371e4aa77cded5814967b0b80b9` |
| PostgreSQL 18.7 I/O matrix | `7a03f3af67fa02c60faee509e42479c78355b66b27f6b7d31802a9f189936e1d` |

The [finite check](../../tests/state/alarm_updates.blood) requires `Proved` across 1,512 states and 19,656 edges: 42 slots × six choices per call, 13 actions per state. It checks classification, ordering, signed differences and separation of warm-ups. It does not prove SQL, clock accuracy or persistence.

```sh
blood test tests/postgres/update_live.blood tests/state/alarm_updates.blood --engine native
(cd .agents/skills && blood test guide-setup/postgres_updates_test.blood --engine native)
```

## Build and controls

The executable sources are at [150fcdb9](https://github.com/martinthommesen/Bloody-OpenMSP/commit/150fcdb915566da13e1099a1f001e481852549f4), including [incident qualification](record-incident.md). Both profiles used the same Ubuntu 24.04 Linux 6.1.158+ x86-64 KVM host: AMD EPYC, 4 vCPUs, 16,401,964 KiB RAM, one 68,768,436,224-byte root filesystem shared with `/tmp`. Blood 0.0.23 (`304e45c1`, store `ce5d0f30`), [locked bsqlite](../../package.lock) 0.1.0 (`f3fc22cb`), native development build, one build job, no verdict cache. PostgreSQL and libpq from the [pinned source builds](../toolchain.md#ci-postgresql-source-build), GCC 13.3.0, `--without-readline --without-icu --with-ssl=openssl`; local build times 87.9 s (17.12) and 84.5 s (18.7), excluding acquisition and host preparation.

| Binary | SHA-256 |
| --- | --- |
| Blood | `94a976eface5c6d2aa6e47ecc67791e0efbd041c6cc01b56c430428855e3d654` |
| pgcheck, development | `e5e358f79c5cc46f566753ef27f31e611082a793d57e75ed12cd21033712a85c` |
| postgres 18.7 | `e4550c5d50c414c8a83da164897248a5a2913f73e7802c5ac7e38f14045bdc9b` |
| libpq 18.7 | `ddc7dd295ae56205d3ff16ca1a15f51b24ad94299e13709608cc6bbe4ac0d475` |
| pg_stat_statements 1.12 | `355cad27eb9a1320e7b6351977cb78da3e64ce6a9215cb9c900231dcd9063efd` |

Before timing the integrated build, the [corrected recovery path](https://github.com/martinthommesen/Bloody-OpenMSP/issues/643) passed serially on 17.12 to 18.7 (206.74 s) and 18.7 to 18.7 (162.15 s). Each had one uncached native pass per phase, zero failures, skips or refusals, and the entry and rollback controls. The separate 18.7 `incident-64` drill also passed (63.86 s): unread commit response, two exact observations, two replays, state unchanged. No private cluster directories remained after these three controls or the two measured runs.

Excluded during development: five successful trials on earlier trees (two pilots, two pre-integration profiles and one sign-in regression check) and five rejected fresh runs (one unclassified live fault, two incorrect 72-commit expectations, two compiler-profile experiments; the diagnostic rerun showed a `release` header where the runner required `native`). No failed run contributed timings. With the final runner all six dedicated selectors refused `OPENMSP_TEST_MEASURE=1` and 17.12 separately refused `updates`, with no timing emitted.

## Interpretation

Latency is elapsed time in the application process, not HTTP or a separate end-user clock. Percentiles use the midpoint median and nearest ranks for p95 and p99. With 36 pairs p99 is the maximum. Standard deviation is the sample estimate. The paired median is not the difference of two unpaired medians.

The host counters cover the 36 pairs together, including bookkeeping between calls. CPU and run-queue time come from the calling thread's `schedstat`; RSS is the process high-water mark through the loop. Linux `pgpgin`/`pgpgout` include unrelated writeback. Process `write_bytes` includes v25 but not server processes. PostgreSQL reports cluster-wide I/O across backends; zero relation I/O during the loop does not mean no dirty buffers. WAL insertion distance, SQL-reported WAL and bytes written cover different work. No counter proves persistence on physical media.

Fixture setup includes preflight, data creation, import and initial readback. Whole-run time also includes compilation, startup, warm-up, correctness checks, restart, dump, restore and cleanup. Those stages are outside call latency and not separately timed. No client/server CPU split by operation, lock-wait trace, cold cache, crash during commit, remote database, concurrent traffic or actual webhook delivery was measured.

- [Incident recovery](record-incident.md) ([#550](https://github.com/martinthommesen/Bloody-OpenMSP/issues/550)): use the session control and reconcile the receipt **before** replay. The alarm's SQL count, delivery count and restart do not verify a lost incident reply.
- [Workspace sizing](../incident-latency.md) ([#554](https://github.com/martinthommesen/Bloody-OpenMSP/issues/554)): preserve both orders and the cost of WAL segment creation. A serial alarm call is not queue, detail or public-reply latency under a busy neighbor; it cannot establish the 200 ms target or throughput.
- [Production profiles](https://github.com/martinthommesen/Bloody-OpenMSP/issues/647): require representative data, repeated load and failover tests, operational recovery and independent acceptance before selection.

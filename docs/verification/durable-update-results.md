# Durable alarm comparison on PostgreSQL 18.7

**Keep v25 as the application store.** The file-backed store finished first in all 36 measured pairs on each run, for both acknowledgement and release. The median extra time for a PostgreSQL update was 52.615 ms before the change and 54.675 ms after it. Combining two queries saved one round trip, with no demonstrated improvement in overall latency. The comparison used a small restored alarm fixture on one emulated host. It supplies no evidence for a production migration, concurrent throughput, or the incident, queue and ticket operations in [#550](https://github.com/martinthommesen/Bloody-OpenMSP/issues/550) and [#554](https://github.com/martinthommesen/Bloody-OpenMSP/issues/554).

## What changed

Opening and qualifying a new session was the largest measured difference. In the first run the median cost through the first business-clock read was 4.562 ms on v25 and 63.244 ms on PostgreSQL. The latter includes connection, identity, transaction and company setup. The timings cannot split these costs. The median time left after setup was 64.199 ms on v25 and 60.951 ms on PostgreSQL.

The [qualification check](../../adapters/database/postgres/client/preflight.blood) now asks for all six session fields and four restricted-login flags in one database round trip. Each command still connects, checks the local peer, starts its own serializable transaction and requires all ten fields before selecting company data. The [live control](../../tests/postgres/qualification.blood) counts one query and statement with no extra session or transaction. Current authorization, locked rechecks, commit handling, the WAL settings and the recovery sequence are unchanged.

After the change, PostgreSQL setup still took 63.050 ms at the median. Its overall p95 rose from 127.601 to 133.664 ms. The paired median gap narrowed between the first and last 18 measurements on both runs: 72.532 → 38.397 ms before and 74.338 → 45.348 ms after. v25 took longer as the trial progressed while PostgreSQL stayed close to 124 ms. The history grew over time, so this design cannot separate growth from run order or cache effects. The PostgreSQL client allocated fewer bytes on the calling thread and often finished the work after setup sooner, including every pair in the second half of both runs. That advantage never covered the extra setup time. A future comparison should time connection, qualification and scope selection separately, keeping the same authority and recovery checks.

## Reproduce the runs

Follow [Compare durable alarm updates](durable-updates.md) at each measured revision. Use the same private build of PostgreSQL and the same host for both. Each link identifies the source used to build and run the test. The workflow, its shell checks and this report were added separately.

| Run | Revision | Git tree |
| --- | --- | --- |
| Before: two qualification queries | [c58e726a0107](https://github.com/martinthommesen/Bloody-OpenMSP/commit/c58e726a0107959b315685e4829c519e4f4befd1) | `7c2da5c7991add699536bda32217181e862e4199` |
| After: one qualification query, also used for the read control | [788405aa860e](https://github.com/martinthommesen/Bloody-OpenMSP/commit/788405aa860e6246d1cf79c9c1cc116d12bdec65) | `5b26e06a44e779fe3639217e0f0c02c8c96dc668` |

The [SQL inventory](../../evidence/durable-alarms/alarm-statements.tsv) hashes the SQL literals in 17 adapter and test files in source order. It covers 50 literals before and 49 after. Only the two qualification queries changed. The hashes identify the SQL texts; the table does not count executions. In a clone with both revisions, run `python3 evidence/durable-alarms/summary.py --check-sql` from the checkout root to compare the inventory with both Git trees.

- Apple M5 Pro, 18 logical CPUs and 48 GiB RAM. Docker Desktop ran Ubuntu 26.04.1 LTS, Linux `7.0.14-linuxkit`, with x86-64 user space emulated on ARM64. The VM exposed 12 CPUs and 32,788,184 KiB of memory. Each unprivileged, network-isolated container had a four-CPU quota and a 768-process limit. Host counters cover the Linux VM. The [host gate](alarm-pair-workflow.md) ran locally after compiler preparation. The preflight load averages were 1.79 before the change, 1.86 after it and 1.84 for the read control. The 30-minute hosted job was not dispatched for these results.
- Blood 0.0.23 (`304e45c1`, store `ce5d0f30`), Clang 21.1.8, GCC 15.2.0, OpenSSL 3.5.5. The supervisor used `blood build pgcheck.main --dev`. Each child used `blood test` with the native engine, default build profile and verdict reuse disabled. Use the per-selection cache preparation in the guide with `BLOOD_JOBS=4` and set `BLOOD_JOBS=1` in the supervisor environment. Native preparation took 853.63, 681.98 and 441.35 seconds respectively. Compilation, qualification and startup are separate from the timings of business commands.
- PostgreSQL 18.7, configured with `--without-readline --without-icu --with-ssl=openssl`. The server used local sockets, a restricted login, `shared_buffers=32MB`, `max_connections=20`, data checksums, synchronous commit, full-page writes and `fsync`. Automatic vacuum and analysis were off only on the disposable restored update target. The read control used its own fresh cluster. v25 used the ordinary file-backed store. Both paths used the same synthetic data, business time, requests, principal, keys and expected durable effects. A successful result required a match after reopening both stores.

| Build input or executable | SHA-256 |
| --- | --- |
| PostgreSQL source archive | `441dfae4280cae3e0425e5f876f80559fb0731c140f1aae22b3e5a54d0411bfd` |
| `postgres` | `87d01b02bb6c1e88e07630a9b8259f0049d6ca67ff2ce5f7cca987c47a1139cc` |
| `libpq.so.5` | `9462a5458e79cb5bc2d513ae46916a8c4e2b107179a6da48ed16278f7cb4d7b3` |
| `blood` | `94a976eface5c6d2aa6e47ecc67791e0efbd041c6cc01b56c430428855e3d654` |
| `pgcheck` (before) | `9b90c8ae1b617f0c7440149931156159c550d9e31fa8a7d6a0d39d0f1321ecc8` |
| `pgcheck` (after) | `9b90c8ae1b617f0c7440149931156159c550d9e31fa8a7d6a0d39d0f1321ecc8` |
| `pgcheck` (read control) | `9b90c8ae1b617f0c7440149931156159c550d9e31fa8a7d6a0d39d0f1321ecc8` |

## Pair accounting

Each repeat began with a new import, restart and logical restore. The [update test](../../tests/postgres/updates.blood) checked the two previous deliveries and drained them before timing. Pair IDs 0–41 use seeds `6450187 + ID` and advance business time one second per pair. Each even ID acknowledges the same alarm and each odd ID releases it. The first store cycles through v25, PostgreSQL, PostgreSQL, v25. Within each run the file and database caches warm naturally and the history grows. There is one foreground command at a time, with a fresh handle or session for each. We did not flush the OS page cache.

Trials 0–5 warm up both stores. Each of the 36 measured pairs has two timed commands. Nine pairs cover each combination of operation and order. Percentiles use nearest rank. Each change produces one event; a synthetic worker claims and completes it on each side before the next pair. This work and response checks are outside the individual command timings.

Both runs committed all 84 offered changes, including warm-ups, with zero refused, timed out, unresolved or failed calls. Each store added 42 matching keyed receipts, 168 journal entries and 42 completed deliveries. Reopening confirmed the final alarm, ordered results, hashes and payloads. No pending delivery remained. Each PostgreSQL run recorded 127 sessions, 381 commits, zero rollbacks, 336 inserts, 252 updates and zero deletes, with no concurrent sessions, deadlocks, conflicts or temporary file activity observed by the checks. The [accounting rules](durable-updates.md#interpret-a-pair) include backend startup transactions and the visible collector work.

## Latency by order and operation

Times in milliseconds. Each column uses the measured pairs for that row. Δ is PostgreSQL minus v25 within a pair. Positive values favor v25. The last two columns count which store completed sooner.

| Run | Pairs | n | v25 p50 | PostgreSQL p50 | Δ p25 | Δ p50 | Δ p75 | Δ p95 | Δ sample SD | v25 faster | PostgreSQL faster |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before | All | 36 | 68.720 | 123.889 | 38.397 | 52.615 | 72.532 | 84.447 | 18.305 | 36 | 0 |
| Before | v25 first | 18 | 68.017 | 124.262 | 46.202 | 55.164 | 72.532 | 84.447 | 17.283 | 18 | 0 |
| Before | PostgreSQL first | 18 | 68.720 | 123.501 | 38.397 | 52.242 | 74.462 | 87.985 | 19.687 | 18 | 0 |
| Before | Acknowledge | 18 | 68.720 | 123.988 | 45.334 | 55.164 | 74.462 | 87.985 | 18.358 | 18 | 0 |
| Before | Release | 18 | 68.431 | 123.812 | 38.397 | 52.242 | 71.992 | 84.447 | 18.758 | 18 | 0 |
| Before | First half | 18 | 49.671 | 123.988 | 61.314 | 72.532 | 81.277 | 87.985 | 10.947 | 18 | 0 |
| Before | Last half | 18 | 78.247 | 123.510 | 34.828 | 38.397 | 50.066 | 55.164 | 9.307 | 18 | 0 |
| After | All | 36 | 69.448 | 124.435 | 45.348 | 54.675 | 74.338 | 88.526 | 18.390 | 36 | 0 |
| After | v25 first | 18 | 69.448 | 123.478 | 45.990 | 54.675 | 75.947 | 88.526 | 18.952 | 18 | 0 |
| After | PostgreSQL first | 18 | 67.903 | 124.444 | 45.348 | 54.540 | 74.338 | 90.335 | 18.357 | 18 | 0 |
| After | Acknowledge | 18 | 67.903 | 123.486 | 45.990 | 54.540 | 74.338 | 90.335 | 18.905 | 18 | 0 |
| After | Release | 18 | 69.448 | 124.523 | 45.348 | 55.470 | 75.947 | 88.526 | 18.404 | 18 | 0 |
| After | First half | 18 | 49.886 | 124.918 | 63.706 | 74.338 | 84.435 | 90.335 | 11.563 | 18 | 0 |
| After | Last half | 18 | 77.245 | 124.164 | 35.900 | 45.348 | 49.955 | 57.299 | 8.446 | 18 | 0 |

## Where the time went

Times in milliseconds. Setup is included in elapsed. Remainder is the per-call difference. The allocation column counts median bytes on the calling thread.

| Run | Store | Elapsed p50 | p95 | Max | Sample SD | Setup p50 | Setup p95 | Remainder p50 | Allocated B |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before | v25 | 68.720 | 94.824 | 99.650 | 18.328 | 4.562 | 6.205 | 64.199 | 18,659,667 |
| Before | PostgreSQL | 123.889 | 127.601 | 127.835 | 1.705 | 63.244 | 65.044 | 60.951 | 814,579 |
| After | v25 | 69.448 | 94.434 | 96.214 | 17.601 | 4.636 | 6.328 | 65.025 | 18,659,667 |
| After | PostgreSQL | 124.435 | 133.664 | 139.318 | 3.532 | 63.050 | 67.278 | 61.186 | 814,643 |

For each pair, subtract v25 from PostgreSQL within each stage, then take the median in milliseconds. Setup ends at the first business-clock read. Remainder runs from that point through return. The last two columns count the pairs where PostgreSQL spent less time in the indicated stage.

| Run | Pairs | n | Setup Δ p50 | Remainder Δ p50 | Setup faster | Remainder faster |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Before | All | 36 | 58.202 | -5.242 | 0 | 20 |
| Before | First half | 18 | 59.231 | 13.366 | 0 | 2 |
| Before | Last half | 18 | 57.548 | -18.068 | 0 | 18 |
| After | All | 36 | 58.807 | -3.982 | 0 | 21 |
| After | First half | 18 | 59.843 | 13.933 | 0 | 3 |
| After | Last half | 18 | 57.178 | -12.833 | 0 | 18 |

## Resources and reconciliation

Counters include the six warm-ups. The interval outside the timed calls is the update loop minus all 84 timed calls. It includes delivery and verification work.

| Measured quantity | Before | After |
| --- | ---: | ---: |
| Fixture setup (s) | 2.663 | 2.673 |
| Update loop (s) | 22.078 | 22.239 |
| Outside timed calls in loop (s) | 14.280 | 14.405 |
| Final reconciliation (s) | 1.189 | 1.188 |
| WAL bytes | 4,745,840 | 4,745,840 |
| WAL writes | 138 | 142 |
| WAL syncs | 135 | 138 |
| Database blocks read | 0 | 0 |
| Database block hits | 151,954 | 151,954 |
| Host CPU busy (%) | 9.340 | 9.359 |
| Load, start → end | 1.37 → 1.40 | 1.92 → 1.61 |
| Available memory, start → end (KiB) | 29,958,384 → 29,967,880 | 30,010,604 → 29,969,468 |
| Postmaster RSS, start → end (KiB) | 30,776 → 30,776 | 30,184 → 30,184 |
| Host sectors read | 89,600 | 0 |
| Host sectors written | 989,184 | 977,216 |
| Network bytes received | 0 | 0 |
| Network bytes sent | 0 | 0 |

## Supervised runs

GNU time covers the full runner invocation. CPU times include child processes. Maximum RSS is the largest reported resident set. Compiler preparation runs separately.

| Run | Wall s | User s | System s | Max RSS KiB | File inputs | File outputs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Before | 192.780 | 201.240 | 9.170 | 1,992,340 | 0 | 1,813,344 |
| After | 193.520 | 201.900 | 9.060 | 1,999,936 | 10,504 | 1,822,720 |
| Read control | 155.730 | 161.450 | 7.550 | 1,991,024 | 0 | 922,384 |

## Read and replay control

Each workload has six measured pairs after its own warm-up. The last row expects matching 404 responses. Durations are milliseconds.

| Workload | v25 p50 | PostgreSQL p50 | Δ p50 | v25 faster | PostgreSQL faster |
| --- | ---: | ---: | ---: | ---: | ---: |
| ListAlarmsPage | 4.536 | 82.504 | 77.926 | 6 | 0 |
| ListAlarmsFiltered | 4.454 | 81.040 | 77.311 | 6 | 0 |
| GetAlarm | 4.318 | 74.852 | 70.452 | 6 | 0 |
| AcknowledgeAlarmReplay | 6.323 | 81.297 | 75.166 | 6 | 0 |
| ClaimDeliveryIdle | 5.075 | 86.569 | 81.865 | 6 | 0 |
| CompleteDeliveryRefused | 5.160 | 80.255 | 75.856 | 6 | 0 |

v25 completed first in all 36 measured read and replay pairs. The negative control returned the expected 404 on both sides in seven pairs, including the warm-up. All three partitions, 13 rows, four receipts and the checkpoint were unchanged. The read control recorded 185 commits, seven rollbacks and 64 sessions. Each collector used one session, two transactions, 13 queries and 15 statements, plus one barrier poll of three queries. The VM load went from 1.44 to 1.41, with 10.043% CPU busy.

The qualification database recorded 49,772 block hits, zero block reads and no inserts, updates or deletes. Across the 79 categories in the cluster-wide `pg_stat_io` view, the client backends recorded 51,736 relation hits, 14 WAL writes and 14 WAL syncs. The WAL writer added three writes and three syncs. These counters have different scopes. An unchanged application fixture can still incur WAL I/O.

## Limits and rejected attempts

The host thresholds were load average at most 2.00 at each endpoint, at least 1 GiB available memory and at most 50% aggregate CPU busy. These samples cannot rule out short bursts of unrelated work. WAL bytes bracket the collectors and include cluster activity. Database block hits and reads cover the qualification database. Disk sectors cover the VM. Postmaster RSS excludes child peaks, and heap counts cover cumulative allocations on the caller thread. The remainder after setup includes authorization, processing, storage and commit. It cannot isolate any of them or measure device latency.

During preparation the runner rejected controls that missed their deadlines when the compiler switched test selections. A diagnostic update run also failed admission: 387 commits instead of 381, an inconsistent comparison of randomized local seals and load 4.09 → 2.86. The runner now checks the transfer seal against the owner's restored inventory. Per-selection compiler caches and isolation of background maintenance allowed the original deadlines, counts and host thresholds to stand. Both recorded update runs passed on the first attempt at their measured revisions. Only complete, admitted reports enter the tables. The earlier contended result in [#645](https://github.com/martinthommesen/Bloody-OpenMSP/issues/645) is separate.

## Recompute the tables

The [before](../../evidence/durable-alarms/alarm-before.json) and [after](../../evidence/durable-alarms/alarm-after.json) receipts include every pair, both orders, outcomes, allocations, counters and host samples. The [read timings](../../evidence/durable-alarms/alarm-reads.json) and [read evidence](../../evidence/durable-alarms/alarm-evidence.json) cover the separate unchanged-state control. Each file is the canonical JSON value from one runner line with a final newline. Run `python3 evidence/durable-alarms/summary.py` from the checkout root to recompute the distributions and check the retained counters, including which I/O measurements should be null. The script uses the Python standard library. Reproducing the database checks requires the [live procedure](durable-updates.md#run-the-comparison).

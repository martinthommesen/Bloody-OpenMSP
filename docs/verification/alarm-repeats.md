# Repeating the alarm acknowledgement comparison

**Keep v25 as the application store.** PostgreSQL took longer in 129 of 144 measured pairs on this host. All four paired medians favored v25 by 4.6600 to 7.0255 ms, including when the sparse profile ran first.

[All 168 paired observations](../../evidence/alarm-updates/fresh-repeats.jsonl) include the warm-ups, caller order, exact differences and accepted collector results. One JSON line covers one fresh profile. The outer `elapsed_ms` times the entire private runner. The inner `result` is its `OPENMSP_UPDATES` object. These are local runs on [49326cb9](https://github.com/martinthommesen/Bloody-OpenMSP/commit/49326cb98a2f81075226e6e34470cbf988237fac), separate from the [earlier measurements on 150fcdb9](alarm-updates.md#results-on-1-january-2027).

## What changed with order

Each session used a new isolated Linux workspace. The first ran `updates` (standard WAL zero-fill) then `updates-sparse`. The second reversed the profiles. Each invocation created its own disposable data and database. Follow the [same workload and pairing rules](alarm-updates.md#what-is-paired) in both orders. Use seeds 64500 to 64541, with v25 first on even seeds. Exclude the first six pairs from latency statistics. Require all 42 to match, including journal, receipt and delivery readback before and after restart and restore.

All times below are milliseconds. For 36 measured pairs the median averages the middle two sorted values. The nearest-rank p95 is the 35th and p99 is the maximum. Differences are PostgreSQL minus v25 **within** each pair. Parentheses count pairs where PostgreSQL took longer. SD is the sample standard deviation of those 36 differences.

| Session · profile | v25 p50 / p95 / p99 | PostgreSQL p50 / p95 / p99 | Paired median | v25 first | PG first | SD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · standard | 14.8430 / 73.6620 / 601.7810 | 20.1180 / 91.3710 / 186.0120 | +4.6600 (31/36) | +7.0950 (17/18) | +3.3085 (14/18) | 71.786 |
| 1 · sparse | 16.3920 / 29.9940 / 38.8410 | 22.9990 / 42.3680 / 45.1960 | +6.0035 (30/36) | +6.3700 (17/18) | +5.1430 (13/18) | 8.913 |
| 2 · sparse | 15.1940 / 21.3760 / 173.3280 | 21.9095 / 92.8320 / 116.0820 | +6.9185 (34/36) | +6.9185 (18/18) | +6.3320 (16/18) | 18.728 |
| 2 · standard | 18.5020 / 38.0520 / 255.7290 | 27.0500 / 83.3070 / 323.8730 | +7.0255 (34/36) | +6.5740 (17/18) | +7.1640 (17/18) | 15.064 |

Sparse initialization cut the WAL initialization write from 16 MiB to one byte in both sessions. It did not consistently lower the median difference. The sparse profile's paired median exceeded standard by 1.3435 ms in session 1 and was 0.1070 ms lower in session 2. Neither profile won on every tail measure. For example, in session 2 with sparse initialization v25 had the lower p95 and PostgreSQL had the lower maximum. The earlier host showed an order-sensitive result. Do not pool these measurements across hosts or assume a tail advantage from 36 observations.

## What the runner counted

All four profiles passed with zero refused, timed-out or failed attempts. Each measured window used 36 PostgreSQL sessions, 108 commits, 792 SQL calls and no rollbacks. Each matched statement digest `4f85b3ccaa1ec4e6c1ad2547d480180091c8a371e4aa77cded5814967b0b80b9`. [Collector rules](alarm-updates.md#admission-and-collector-checks) require current statistics at both boundaries, no other sessions at each database observation and separate client, database and Linux observations.

| Session · profile | Setup s | Runner s | WAL init bytes / µs | WAL written bytes / syncs | SQL µs | Caller CPU / wait ms | Peak KiB | Host in / out KiB | Host busy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · standard | 8.964 | 345.967 | 16,777,216 / 66,092 | 19,480,576 / 38 | 155,044 | 1407.07 / 11.29 | 38,800 | 4 / 36,188 | 24.64% |
| 1 · sparse | 5.693 | 280.443 | 1 / 998 | 2,703,361 / 40 | 147,630 | 775.12 / 8.50 | 38,752 | 12 / 19,676 | 23.57% |
| 2 · sparse | 6.054 | 261.838 | 1 / 546 | 2,703,361 / 41 | 210,465 | 897.88 / 21.28 | 38,676 | 12 / 19,904 | 23.21% |
| 2 · standard | 6.846 | 248.954 | 16,777,216 / 222,800 | 19,480,576 / 39 | 203,168 | 1065.43 / 25.00 | 38,768 | 16 / 36,044 | 26.91% |

| Session · profile | WAL insertion / SQL bytes | Relation read / write bytes | Caller write bytes | Load before / after | Stats polls before / after |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · standard | 2,412,376 / 2,400,505 | 0 / 0 | 19,460,096 | 1.74 / 1.74 | 1 / 1 |
| 1 · sparse | 2,412,376 / 2,400,505 | 0 / 0 | 19,460,096 | 1.84 / 1.84 | 1 / 1 |
| 2 · sparse | 2,412,376 / 2,400,505 | 0 / 0 | 19,464,192 | 1.74 / 1.74 | 1 / 1 |
| 2 · standard | 2,412,376 / 2,400,505 | 0 / 0 | 19,456,000 | 1.61 / 1.61 | 1 / 1 |

The CPU, scheduler wait, process high-water memory and Linux I/O figures cover the combined workload. They cannot attribute resources to either backend. Host counters include other activity. PostgreSQL's relation and WAL counters have different scopes. The [timing boundaries](alarm-updates.md#interpretation) exclude setup, readback, restart, dump, restore and cleanup from the paired calls. There was no concurrent writer load.

## Controls and exclusions

- An initial cold invocation failed at the fresh controls stage after 123.261 s. No pair timing was accepted. The 120 s control deadline stayed unchanged. Both successful sessions first built the native control and update tests without selectors, with the verdict cache disabled. Data and database caches were left alone. Prebuild time is outside the runner column.
- Between sessions a disposable negative control removed one Acme receipt from the in-memory readback after all 42 pairs. The fresh live stage exited 1, retained `Attempted pairs=42 refusals=0 timeouts=0 failures=0 rejected_runs=1` and withheld all timings. No database record was removed. This probe was excluded from the measured build.
- The outer collection session for the negative control and the second comparison returned status 1. Both individual runner commands recorded status 0, including the check for the expected negative exit. The tables use the individual command results and full terminal receipts. The collection status is unexplained.
- Before the second session the separate [recovery qualification](postgres-runner.md) passed fresh, reopened and restored on 17.12 to 18.7 and 18.7 to 18.7. Both timing sessions used 18.7 only.
- Applying the archived collector and admission changes in either order to the [shared comparison base](https://github.com/martinthommesen/Bloody-OpenMSP/tree/00f429d62b1fdeff2c5505416893321729586a62/handoff/patches) reproduced Git tree `9d7075bcb6fd42b8f728d04fd50ecb655e022a66`. That check established source identity only.

## Build and limits

The workspace reported Linux 6.18.64 x86-64 on AMD EPYC 9V74, five visible CPUs and a parent quota of four CPUs and 16 GiB. Each unprivileged, network-isolated container requested three CPUs and 10 GiB. No other database trials ran alongside the measurements. Both sessions used the pinned Blood 0.0.23 toolchain and frozen dependencies. Each built `pgcheck.main` in development mode and used the [private PostgreSQL runner](alarm-updates.md#reproduce-locally). The following SHA-256 values were recorded during the second session only.

| Binary | SHA-256 |
| --- | --- |
| Blood | `94a976eface5c6d2aa6e47ecc67791e0efbd041c6cc01b56c430428855e3d654` |
| pgcheck | `e41a404dc4f1109f462141f60d63f9bb6f4f0182e1aa2882cd74f093386e46d0` |
| 17.12 postgres | `ce4ed5bf022ecc519db2dea320fe9cd5d6f2a1e4c2db23114c4f42300726848f` |
| 18.7 postgres | `b73cbd308dfd742dbd1f54bbb445d8d0f5fcb0d6900c5634727e42dcfbd4163f` |
| 17.12 libpq.so.5 | `15a90dbab0b5b3628c29f9d58215e25007e6fe5bb70ad00898c23fa41765ab6a` |
| 18.7 libpq.so.5 | `ab4297ce6324b77954481557fde160ddc80acdb8ba75c6d8946d3a62063707de` |
| 18.7 pg_stat_statements.so | `251f910a7a9ad6e27c9f4345d1cf844fa51d5006320e59d89769aeffe4ad9c4c` |

A serial acknowledgement cannot establish workspace response time, failover under sustained load, deployment cost or an enterprise capacity limit. Keep the incident receipt and replay checks separate from the timings. For a backend decision, repeat the actual operator and worker workloads at matched concurrency, input rate and recovery guarantees.

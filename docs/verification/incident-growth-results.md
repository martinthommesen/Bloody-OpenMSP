# One incident on the local v25 store

**At 48 extra monitors, 48 resources, 48 services and 1,152 readings in the selected company, ticket detail, reply and worker p95 all more than doubled.** This was the first tested size with at least twice baseline p95 **and** 5 ms extra in every round of all three runs. At 24, only run C met that rule for the reply and worker. The full queue never met it for selected-company growth alone. No measured operation exceeded 200 ms. These are in-process measurements, not a service-level guarantee.

**Recommendation:** before adding the 48/1,152 increment to a company of this shape, repeat the [comparison](incident-growth.md) on the intended host. Size against the worker’s two commits and the interactive reply, not ticket lookup alone. For larger installations, first test reading the authorized records once per page and writing only the changed records and their evidence. Preserve authorization, journal, receipt and delivery checks; do not turn off writer validation. There is no measured customer limit or saturation point here.

## What got slower

- **Larger selected company.** Extra bytes appeared at load for the pages, not reader open. At +24, detail load rose from 252 to 684 KiB while opening still read 17.2 KiB. At +95, load took 5.92 ms of the mean 8.28 ms detail, versus 1.04 ms for authorization, selection and related command work. On writes, additional reads already appeared at writer open. At +95 the worker spent 24.01 ms of 33.64 ms committing and wrote 2,526.6 KiB per cycle. The reply spent 12.60 ms of 17.44 ms committing and wrote 1,345.4 KiB. The successful exclusive step was only 0.06 and 0.03 ms respectively.
- **Large idle neighbor.** Queue and detail read and allocated exactly the baseline amounts. Reply acquisition reads rose from 80.6 to 3,184.6 KiB despite the unchanged 92 KiB load. The ordinary bsqlite writer validates the database during open. Moving unrelated data out of the selected company did not remove this cost or all the extra commit work.
- **Same neighbor writing.** Compared with idle, all four operations crossed the slowdown rule in every round. Failed opens plus backoff cost 28–30 ms on average, about 92% of queue time. Busy worker p95 ranged from 52.42 to 83.76 ms across runs. This is one deliberately overlapping write per operation, not a contention curve.
- **Private history or files.** Both increased page load bytes and rewrite cost without changing the returned pages. Detail load rose to 576 KiB for notes and 684 KiB for files. Neither met the slowdown rule across all rounds. The attachment case varies small files and metadata together, not large-object transfer.

## Slowdown check

Number of the nine matched rounds where p95 was at least double the control **and** at least 5 ms slower. Each round has 34 observations per case and operation; the control is the same round’s baseline, except Busy uses Idle. A consistent signal requires nine of nine. At Acme +48, even the smallest increases across rounds were 6.27 ms for detail, 11.27 ms for reply and 22.41 ms for the worker.

| Case | Queue | Detail | Reply | Worker |
| --- | --- | --- | --- | --- |
| Acme +24 | 0 | 2 | 4 | 5 |
| Acme +48 | 1 | 9 | 9 | 9 |
| Acme +95 | 1 | 9 | 9 | 9 |
| Idle | 0 | 0 | 4 | 0 |
| Busy | 9 | 9 | 9 | 9 |
| History | 0 | 1 | 0 | 0 |
| Attachments | 0 | 1 | 3 | 4 |

## Reproduction record

On 1 January 2027, run A and two fresh-process repeats B and C used [e91b0547](https://github.com/martinthommesen/Bloody-OpenMSP/commit/e91b05476a7d484795018d5844b6cde6c2e3e31e), based on `9597e880`. The [measurement plan and commands](incident-growth.md#reproduce-the-comparison) are in that commit. Native release, Blood 0.0.23 `304e45c1`, store vintage `ce5d0f30`, [locked](../../package.lock) bsqlite 0.1.0 `f3fc22cb`, clang 18.1.3, OpenSSL 3.5.10. Ubuntu 24.04.5 LTS, Linux 6.1.158+ x86-64 KVM, AMD EPYC, four vCPUs (two cores, two threads each), 16,401,964 KiB RAM, no swap, local ext4 temporary files. No competing build or load generator in the VM; host contention and physical storage were not controlled.

Each invocation regenerated the seven [source images](incident-growth.md#what-stays-fixed), used seed `627554`, one foreground journey at a time, one worker cycle per journey and no additional writer except in Busy. Each had three rounds of one warmup and 34 recorded journeys per case. Trial loops took 69.975, 72.296 and 69.165 seconds including checks and warmups, excluding build and fixture generation.

Each case/operation had **306 offered, accepted and completed**, zero timed out, failed, refused, missing or unresolved. Across 2,448 measured journeys, all 9,792 operations passed; 2,448 public replies, 2,448 creation deliveries and 1,224 West appends reconciled. An additional 72 warmup journeys passed and are excluded. There were 24,480 successful store opens plus 3,663 retries, all retries in Busy. These are application outcomes, not network timeout observations.

## Latency and throughput

Each set of percentiles describes 102 samples from one invocation; p99 is the 101st, so it is sensitive to a few observations. A, B and C are in execution order, not ranked by speed. Percentiles are not pooled across processes. Ratios use unrounded A p95 against baseline except **Busy versus Idle**. Ops/s uses all 306 completions divided by their summed active seconds. Opens and retries are totals for those 306 operations, with retries included in opens.

| Case | Operation | A: p50 / p95 / p99 (ms) | B: p50 / p95 / p99 (ms) | C: p50 / p95 / p99 (ms) | p95 ratio A | Ops/s | Opens | Retries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | Queue | 1.61 / 3.08 / 3.39 | 1.56 / 3.19 / 3.29 | 1.31 / 3.00 / 3.55 | — | 571.4 | 612 | 0 |
| Baseline | Detail | 1.79 / 3.81 / 4.17 | 1.76 / 3.98 / 4.17 | 1.59 / 3.80 / 4.42 | — | 462.5 | 1224 | 0 |
| Baseline | Reply | 3.83 / 6.15 / 6.87 | 3.94 / 6.69 / 7.63 | 3.63 / 5.92 / 6.37 | — | 240.8 | 612 | 0 |
| Baseline | Worker | 8.07 / 11.84 / 12.49 | 7.98 / 12.11 / 16.19 | 7.41 / 11.63 / 14.22 | — | 121.2 | 612 | 0 |
| Acme +24 | Queue | 2.24 / 4.33 / 5.40 | 2.32 / 4.55 / 6.03 | 2.15 / 4.34 / 5.06 | 1.41× | 381.5 | 612 | 0 |
| Acme +24 | Detail | 3.37 / 7.38 / 8.27 | 3.61 / 7.57 / 8.63 | 3.12 / 7.29 / 9.54 | 1.94× | 237.9 | 1224 | 0 |
| Acme +24 | Reply | 7.46 / 13.24 / 18.12 | 7.90 / 13.01 / 14.15 | 7.44 / 13.14 / 13.79 | 2.15× | 117.5 | 612 | 0 |
| Acme +24 | Worker | 14.14 / 25.57 / 30.93 | 15.92 / 25.69 / 29.08 | 14.44 / 24.33 / 25.64 | 2.16× | 60.5 | 612 | 0 |
| Acme +48 | Queue | 2.89 / 5.83 / 8.72 | 2.86 / 5.86 / 5.97 | 2.76 / 5.20 / 5.74 | 1.90× | 296.2 | 612 | 0 |
| Acme +48 | Detail | 5.01 / 11.19 / 11.93 | 4.97 / 11.04 / 12.96 | 4.53 / 10.31 / 11.13 | 2.94× | 163.4 | 1224 | 0 |
| Acme +48 | Reply | 10.64 / 18.26 / 20.86 | 10.98 / 19.53 / 19.89 | 10.54 / 17.89 / 19.43 | 2.97× | 83.1 | 612 | 0 |
| Acme +48 | Worker | 20.33 / 35.52 / 41.25 | 22.61 / 37.46 / 38.74 | 21.50 / 35.34 / 38.05 | 3.00× | 41.3 | 612 | 0 |
| Acme +95 | Queue | 3.44 / 7.13 / 8.29 | 3.57 / 7.17 / 7.71 | 3.75 / 6.94 / 7.96 | 2.32× | 234.9 | 612 | 0 |
| Acme +95 | Detail | 6.70 / 15.25 / 16.90 | 6.54 / 14.50 / 15.50 | 6.64 / 15.02 / 16.67 | 4.01× | 120.7 | 1224 | 0 |
| Acme +95 | Reply | 15.37 / 27.50 / 30.11 | 16.18 / 25.53 / 28.88 | 15.93 / 27.20 / 28.48 | 4.47× | 57.3 | 612 | 0 |
| Acme +95 | Worker | 28.95 / 50.46 / 55.73 | 31.34 / 50.46 / 53.22 | 31.60 / 49.65 / 52.21 | 4.26× | 29.7 | 612 | 0 |
| Idle | Queue | 1.53 / 3.40 / 5.13 | 1.67 / 3.72 / 4.56 | 1.61 / 3.47 / 3.89 | 1.10× | 487.6 | 612 | 0 |
| Idle | Detail | 1.68 / 3.98 / 5.38 | 1.72 / 4.07 / 4.56 | 1.62 / 3.85 / 4.20 | 1.05× | 443.0 | 1224 | 0 |
| Idle | Reply | 6.78 / 12.60 / 13.76 | 7.04 / 13.07 / 13.75 | 6.85 / 12.05 / 14.06 | 2.05× | 124.0 | 612 | 0 |
| Idle | Worker | 11.27 / 20.25 / 22.00 | 11.63 / 20.59 / 22.13 | 11.30 / 19.64 / 21.94 | 1.71× | 75.9 | 612 | 0 |
| Busy | Queue | 30.58 / 32.33 / 34.92 | 30.60 / 33.35 / 63.64 | 30.62 / 32.12 / 62.16 | 9.51× | 32.6 | 1520 | 908 |
| Busy | Detail | 32.39 / 33.77 / 36.10 | 32.57 / 34.36 / 65.32 | 32.33 / 33.32 / 35.36 | 8.48× | 31.1 | 2136 | 912 |
| Busy | Reply | 40.48 / 42.97 / 73.25 | 41.01 / 47.31 / 73.37 | 40.47 / 42.94 / 44.18 | 3.41× | 24.7 | 1527 | 915 |
| Busy | Worker | 48.74 / 52.42 / 82.36 | 49.38 / 83.76 / 86.24 | 48.67 / 53.34 / 57.25 | 2.59× | 20.2 | 1540 | 928 |
| History | Queue | 2.16 / 4.39 / 5.88 | 1.91 / 4.39 / 4.66 | 1.98 / 4.15 / 4.77 | 1.43× | 408.7 | 612 | 0 |
| History | Detail | 3.11 / 7.35 / 8.20 | 2.99 / 6.89 / 7.17 | 2.73 / 6.89 / 7.97 | 1.93× | 258.7 | 1224 | 0 |
| History | Reply | 5.46 / 9.74 / 10.26 | 5.72 / 9.90 / 10.58 | 5.58 / 9.44 / 10.56 | 1.58× | 159.6 | 612 | 0 |
| History | Worker | 12.13 / 18.60 / 20.81 | 13.16 / 19.51 / 22.47 | 11.79 / 17.80 / 18.73 | 1.57× | 77.0 | 612 | 0 |
| Attachments | Queue | 2.67 / 4.58 / 5.86 | 2.76 / 4.65 / 5.33 | 2.61 / 4.40 / 4.81 | 1.49× | 349.9 | 612 | 0 |
| Attachments | Detail | 4.28 / 7.77 / 9.76 | 4.70 / 7.85 / 8.29 | 4.10 / 7.70 / 8.87 | 2.04× | 209.3 | 1224 | 0 |
| Attachments | Reply | 7.18 / 11.99 / 17.19 | 7.68 / 12.23 / 13.62 | 7.05 / 11.59 / 12.55 | 1.95× | 124.0 | 612 | 0 |
| Attachments | Worker | 14.50 / 23.96 / 28.18 | 16.27 / 25.04 / 27.38 | 14.12 / 23.75 / 25.68 | 2.02× | 60.7 | 612 | 0 |

### Worker delay

Time from cycle start to the offline receiver, **within** the Worker times above. Store size is the initial database file, not bytes written during the run.

| Case | Store KiB | A: dispatch p50 / p95 / p99 (ms) | B: dispatch p50 / p95 / p99 (ms) | C: dispatch p50 / p95 / p99 (ms) |
| --- | --- | --- | --- | --- |
| Baseline | 72 | 4.07 / 5.99 / 8.51 | 4.04 / 6.45 / 8.73 | 3.76 / 5.93 / 8.93 |
| Acme +24 | 760 | 7.06 / 12.21 / 16.99 | 7.99 / 13.10 / 14.27 | 7.27 / 12.65 / 14.01 |
| Acme +48 | 1444 | 10.39 / 18.09 / 22.57 | 11.26 / 18.85 / 19.69 | 10.80 / 18.25 / 20.15 |
| Acme +95 | 2716 | 14.52 / 26.18 / 28.56 | 15.66 / 25.88 / 29.73 | 15.07 / 25.84 / 27.72 |
| Idle | 2724 | 5.76 / 10.20 / 11.73 | 5.82 / 10.60 / 11.14 | 5.58 / 10.10 / 12.46 |
| Busy | 2724 | 39.01 / 40.98 / 73.93 | 39.65 / 72.54 / 74.49 | 39.11 / 41.52 / 44.27 |
| History | 180 | 5.97 / 9.48 / 10.95 | 6.35 / 9.75 / 12.00 | 5.89 / 9.26 / 9.82 |
| Attachments | 288 | 7.55 / 12.03 / 18.88 | 8.51 / 12.77 / 14.90 | 7.31 / 11.93 / 12.71 |

## Where each operation spent time and bytes

Arithmetic means over 306 operations. Times in ms; `—` means no such phase or transfer. [Counter boundaries](incident-growth.md#read-a-row) include instrumentation. Read and write open are successful acquisitions, with the exclusive step separated for writers. Retries here are elapsed time, not counts. Read KiB gives acquisition, company load and total; the first two are subsets of the third. Writes include journal traffic. Heap is cumulative allocation per operation, not peak memory.

| Case | Op | Read open | Write open | Exclusive | Retries | Load | Command | Commit | Heap MiB | Read KiB: open / load / all | Write KiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | Queue | 0.38 | — | — | — | 0.34 | 0.26 | — | 1.80 | 8.6 / 92.0 / 100.6 | — |
| Baseline | Detail | 0.70 | — | — | — | 0.80 | 0.22 | — | 2.61 | 17.2 / 252.0 / 269.2 | — |
| Baseline | Reply | 0.18 | 0.25 | 0.03 | — | 0.33 | 0.10 | 3.14 | 2.24 | 80.6 / 92.0 / 192.6 | 200.1 |
| Baseline | Worker | — | 0.56 | 0.06 | — | 0.59 | 0.12 | 6.81 | 3.89 | 156.6 / 144.0 / 336.7 | 384.3 |
| Acme +24 | Queue | 0.40 | — | — | — | 1.02 | 0.39 | — | 3.66 | 8.6 / 236.0 / 244.6 | — |
| Acme +24 | Detail | 0.75 | — | — | — | 2.52 | 0.45 | — | 8.20 | 17.2 / 684.0 / 701.2 | — |
| Acme +24 | Reply | 0.18 | 1.13 | 0.03 | — | 0.85 | 0.11 | 6.07 | 6.96 | 1264.6 / 240.0 / 1732.6 | 588.6 |
| Acme +24 | Worker | — | 2.32 | 0.06 | — | 1.76 | 0.15 | 12.12 | 13.33 | 2788.6 / 648.0 / 3668.7 | 1153.2 |
| Acme +48 | Queue | 0.43 | — | — | — | 1.63 | 0.46 | — | 5.68 | 8.6 / 380.0 / 388.6 | — |
| Acme +48 | Detail | 0.78 | — | — | — | 4.14 | 0.67 | — | 14.24 | 17.2 / 1116.0 / 1133.2 | — |
| Acme +48 | Reply | 0.19 | 1.35 | 0.03 | — | 1.42 | 0.11 | 8.77 | 11.66 | 1956.6 / 380.0 / 2720.6 | 900.9 |
| Acme +48 | Worker | — | 2.99 | 0.06 | — | 3.06 | 0.17 | 17.79 | 21.00 | 4164.6 / 796.0 / 5248.7 | 1789.9 |
| Acme +95 | Queue | 0.44 | — | — | — | 2.35 | 0.62 | — | 7.70 | 8.6 / 556.0 / 564.6 | — |
| Acme +95 | Detail | 0.79 | — | — | — | 5.92 | 1.04 | — | 20.32 | 17.2 / 1644.0 / 1661.2 | — |
| Acme +95 | Reply | 0.19 | 2.26 | 0.03 | — | 1.98 | 0.20 | 12.60 | 16.90 | 4192.6 / 568.0 / 5372.6 | 1345.4 |
| Acme +95 | Worker | — | 4.77 | 0.06 | — | 4.44 | 0.18 | 24.01 | 33.06 | 8572.6 / 1232.0 / 10088.7 | 2526.6 |
| Idle | Queue | 0.47 | — | — | — | 0.42 | 0.31 | — | 1.80 | 8.6 / 92.0 / 100.6 | — |
| Idle | Detail | 0.72 | — | — | — | 0.84 | 0.23 | — | 2.61 | 17.2 / 252.0 / 269.2 | — |
| Idle | Reply | 0.18 | 1.83 | 0.03 | — | 0.36 | 0.11 | 5.41 | 6.47 | 3184.6 / 92.0 / 4448.6 | 300.3 |
| Idle | Worker | — | 3.99 | 0.06 | — | 0.65 | 0.14 | 8.18 | 9.85 | 6556.6 / 156.0 / 7864.7 | 448.4 |
| Busy | Queue | 0.56 | — | — | 28.23 | 0.51 | 0.39 | — | 1.80 | 8.6 / 92.0 / 100.6 | — |
| Busy | Detail | 1.24 | — | — | 28.36 | 1.42 | 0.39 | — | 2.61 | 17.2 / 252.0 / 269.2 | — |
| Busy | Reply | 0.41 | 2.82 | 0.05 | 28.63 | 0.68 | 0.20 | 7.39 | 6.27 | 3228.6 / 92.0 / 4440.6 | 236.2 |
| Busy | Worker | — | 6.73 | 0.10 | 29.69 | 1.09 | 0.23 | 11.45 | 10.50 | 6656.9 / 148.0 / 7972.9 | 468.4 |
| History | Queue | 0.42 | — | — | — | 0.85 | 0.34 | — | 3.52 | 8.6 / 200.0 / 208.6 | — |
| History | Detail | 0.74 | — | — | — | 2.16 | 0.47 | — | 7.96 | 17.2 / 576.0 / 593.2 | — |
| History | Reply | 0.18 | 0.29 | 0.03 | — | 0.77 | 0.11 | 4.74 | 5.77 | 188.6 / 200.0 / 408.6 | 412.4 |
| History | Worker | — | 0.71 | 0.07 | — | 1.63 | 0.16 | 10.28 | 10.37 | 368.6 / 376.0 / 780.7 | 804.7 |
| Attachments | Queue | 0.44 | — | — | — | 1.08 | 0.44 | — | 3.84 | 8.6 / 236.0 / 244.6 | — |
| Attachments | Detail | 0.84 | — | — | — | 2.82 | 0.58 | — | 8.74 | 17.2 / 684.0 / 701.2 | — |
| Attachments | Reply | 0.20 | 0.83 | 0.03 | — | 0.93 | 0.12 | 5.81 | 7.23 | 608.6 / 236.0 / 936.6 | 560.6 |
| Attachments | Worker | — | 1.70 | 0.06 | — | 1.86 | 0.16 | 12.54 | 13.36 | 1304.6 / 524.0 / 2008.7 | 1105.1 |

## Separate observations and unavailable operations

- **Historical v24.** On the same [candidate in #480](https://github.com/martinthommesen/Bloody-OpenMSP/pull/480), warm one-ticket `GetWorkItem` median/p95 was 0.64908/1.06427 ms small, 0.64748/1.03803 ms with other-company growth and 15.13711/20.24734 ms with selected-company growth. The one-item `ListWorkItems` medians were 0.65802, 0.65396 and 15.13773 ms. That was one loopback client and uninstrumented release binaries. The change from 16.16064 to 15.13711 ms compared **builds** with selected growth; it was not the effect of growth. Do not compare those RPC timings directly to whole workspace pages here.
- **Generated data.** The [growth source](https://github.com/martinthommesen/Bloody-OpenMSP/blob/31d47268f2337404c417e00129bc8c33152cbc79/handoff/patches/incident-growth.patch) specified counts. The [observation source](https://github.com/martinthommesen/Bloody-OpenMSP/blob/31d47268f2337404c417e00129bc8c33152cbc79/handoff/patches/incident-observations.patch) exercised accounting. Neither supplied these timings. The [matched-rate workload in #554](https://github.com/martinthommesen/Bloody-OpenMSP/issues/554) must measure end-to-end contention; the stored 9M/50M inventory, worker scaling, recovery and cost per outcome in [#654](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654) cannot be extrapolated from these files or generator timings.
- **Durable PostgreSQL on this revision:** queue unavailable, ticket detail unavailable, public reply unavailable, TMF621 worker cycle unavailable. The [record qualification](../../adapters/database/postgres/transactions.blood) selects alarm operations and delivery commands for [TMF642 hubs](../../adapters/database/postgres/deliveries.blood); the [worker](../../worker/local/commands.blood) uses v25. A [client preflight](postgres-preflight.md), alarm timings or a narrower transition test are not substitutes. When [#550](https://github.com/martinthommesen/Bloody-OpenMSP/issues/550) supports each operation, import the same verified starting images and run the same requests, clocks, overlaps, receiver and reconciliation before comparing costs. No PostgreSQL application timing is claimed here.

# One incident on the local v25 store

**The first consistent slowdown was in saving a reply and delivering the pending event.** With 48 extra monitors, 48 resources, 48 services and 1,152 readings in the selected company, reply p95 rose from 5.21–6.40 ms to 16.78–18.43 ms and the worker’s from 9.79–12.44 ms to 34.63–35.99 ms. Both at least doubled and added 5 ms in all nine matched rounds. The queue and single-snapshot detail page never met both conditions consistently, even at +95. No measured operation exceeded 200 ms. This is in-process timing, not a service-level guarantee.

**Recommendation:** start the [host rehearsal](incident-growth.md) at +24 and repeat before planning for +48. Budget for the worker’s two commits and the interactive reply, not ticket lookup alone. At +48, commit work took about 70% of each write path’s elapsed time. Test changing only the affected records and their evidence before increasing the workload. Preserve writer validation, authorization, receipts, journal and delivery checks. This experiment does not establish a maximum company size.

## What got slower

- **Reading the larger company.** The first extra page bytes appeared during load, not reader open. At +24, detail load rose from 72 to 216 KiB while opening still read 4.3 KiB. At +95, load took 2.17 ms of the mean 3.20 ms detail, versus 0.76 ms for in-memory checks, selection and rendering together. The largest matched detail p95 increase at +95 was 4.18 ms.
- **Writing to it.** Additional reads already appeared at writer open. At +24, acquisition reads for the reply rose from 84.6 to 1,272.6 KiB. At +95 the worker spent 21.66 ms of 32.17 ms committing and wrote 2,406.4 KiB per cycle. The reply spent 11.80 ms of 17.34 ms committing and wrote 1,285.3 KiB. The successful exclusive step took just 0.06 and 0.03 ms respectively.
- **Large idle neighbor.** Queue and detail read and allocated exactly the baseline amounts. Reply acquisition reads rose from 84.6 to 3,200.6 KiB despite the unchanged 84 KiB load. The ordinary bsqlite writer validates the database during open. Moving unrelated data out of the selected company did not remove this cost or all the extra commit work.
- **Same neighbor writing.** Compared with idle, all four operations crossed the slowdown rule in every round. Failed opens plus backoff cost 26.76–27.88 ms on average, about 92% of queue time and 94% of detail time. Busy worker p95 ranged from 51.96 to 53.94 ms. This is one deliberately overlapping write per operation, not a contention curve.
- **Private history or files.** Both increased page load bytes and rewrite cost without changing the returned pages. Detail load rose to 180 KiB for notes and 216 KiB for files. Neither met the slowdown rule across all rounds. The attachment case varies small files and metadata together, not large-object transfer.

## Slowdown check

Number of the nine matched rounds where p95 was at least double the control **and** at least 5 ms slower. Each round has 34 observations per case and operation; the control is the same round’s baseline, except Busy uses Idle. A consistent signal requires nine of nine. At Acme +48, the smallest increases were 9.17 ms for reply and 18.31 ms for the worker. At +24 both were already slower, but the rule was met in only five and seven rounds respectively.

| Case | Queue | Detail | Reply | Worker |
| --- | --- | --- | --- | --- |
| Acme +24 | 0 | 0 | 5 | 7 |
| Acme +48 | 0 | 0 | 9 | 9 |
| Acme +95 | 1 | 0 | 9 | 9 |
| Idle | 0 | 0 | 6 | 2 |
| Busy | 9 | 9 | 9 | 9 |
| History | 0 | 0 | 0 | 1 |
| Attachments | 0 | 0 | 4 | 7 |

## Reproduction record

On 1 January 2027, run A and two fresh-process repeats B and C used [5015c60f](https://github.com/martinthommesen/Bloody-OpenMSP/commit/5015c60f282e318a8a503a998a99f88a94a3a36b), based on `c5280924` with the [ticket snapshot](../adr/0009-ticket-read-snapshot.md). The [measurement plan and commands](incident-growth.md#reproduce-the-comparison) are in that commit. Native release, Blood 0.0.23 `304e45c1`, store vintage `ce5d0f30`, [locked](../../package.lock) bsqlite 0.1.0 `f3fc22cb`, clang 18.1.3, OpenSSL 3.5.10. Ubuntu 24.04.5 LTS, Linux 6.1.158+ x86-64 KVM, AMD EPYC, four vCPUs (two cores, two threads each), 16,401,964 KiB RAM, no swap, local ext4 temporary files. No competing build or load generator in the VM; host contention and physical storage were not controlled.

Each invocation regenerated the seven [source images](incident-growth.md#what-stays-fixed), used seed `627554`, one foreground journey at a time, one worker cycle per journey and no additional writer except in Busy. Each had three rounds of one warmup and 34 recorded journeys per case. Trial loops took 60.429, 67.649 and 70.007 seconds including checks and warmups, excluding build and fixture generation.

Each case/operation had **306 offered, accepted and completed**, zero timed out, failed, refused, missing or unresolved. Across 2,448 measured journeys, all 9,792 operations passed; 2,448 public replies, 2,448 creation deliveries and 1,224 West appends reconciled. An additional 72 warmup journeys passed and are excluded. The measured operations made 20,700 acquisition attempts: 17,136 successful transactions and 3,564 retries, all retries in Busy. They opened the main file 28,842 times. These are application outcomes, not network timeout observations.

The [96 numeric summaries](../../evidence/incident-growth/runs.tsv) preserve one row per run, case and operation. Use the three `round_*_p95_ns` columns for the matched comparisons. Dispatch percentiles are blank outside the worker. From `elapsed_ns` onward the columns are sums over 102 operations, not per-call values.

## Latency and throughput

Each set of percentiles describes 102 samples from one invocation; p99 is the 101st, so it is sensitive to a few observations. A, B and C are in execution order, not ranked by speed. Percentiles are not pooled across processes. Ratios use unrounded A p95 against baseline except **Busy versus Idle**. Ops/s uses all 306 completions divided by their summed active seconds. The Opens column includes retries. Main FDs gives the number of successful main-file descriptor opens, including writer header checks. In quiet cases the four operations took 2/1/2/2 transactions but 2/1/3/4 descriptor opens per journey.

| Case | Operation | A: p50 / p95 / p99 (ms) | B: p50 / p95 / p99 (ms) | C: p50 / p95 / p99 (ms) | p95 ratio A | Ops/s | Opens | Retries | Main FDs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | Queue | 1.60 / 2.34 / 3.14 | 1.58 / 3.14 / 3.25 | 1.86 / 2.94 / 3.34 | — | 571.4 | 612 | 0 | 612 |
| Baseline | Detail | 0.85 / 1.53 / 1.80 | 0.78 / 1.72 / 1.89 | 0.89 / 1.62 / 1.82 | — | 1060.6 | 306 | 0 | 306 |
| Baseline | Reply | 3.36 / 5.21 / 6.15 | 3.95 / 6.40 / 7.63 | 4.15 / 5.86 / 6.26 | — | 250.3 | 612 | 0 | 918 |
| Baseline | Worker | 6.57 / 9.79 / 11.61 | 7.72 / 12.44 / 13.39 | 8.33 / 11.56 / 13.96 | — | 129.2 | 612 | 0 | 1224 |
| Acme +24 | Queue | 2.28 / 4.20 / 4.34 | 2.37 / 4.58 / 5.07 | 2.43 / 4.19 / 4.60 | 1.80× | 390.5 | 612 | 0 | 612 |
| Acme +24 | Detail | 1.45 / 2.57 / 2.80 | 1.42 / 2.98 / 3.87 | 1.31 / 2.79 / 3.67 | 1.68× | 611.5 | 306 | 0 | 306 |
| Acme +24 | Reply | 7.16 / 11.29 / 13.00 | 8.03 / 12.61 / 14.11 | 7.87 / 13.12 / 15.16 | 2.17× | 118.4 | 612 | 0 | 918 |
| Acme +24 | Worker | 13.97 / 23.16 / 24.15 | 15.70 / 23.19 / 26.05 | 15.40 / 25.15 / 27.19 | 2.37× | 62.2 | 612 | 0 | 1224 |
| Acme +48 | Queue | 2.92 / 5.41 / 5.86 | 3.04 / 5.92 / 6.27 | 3.26 / 5.76 / 6.04 | 2.31× | 292.9 | 612 | 0 | 612 |
| Acme +48 | Detail | 1.87 / 3.85 / 4.09 | 2.04 / 4.20 / 4.46 | 2.50 / 4.08 / 4.53 | 2.52× | 421.8 | 306 | 0 | 306 |
| Acme +48 | Reply | 9.92 / 16.78 / 17.99 | 10.70 / 17.44 / 19.23 | 11.54 / 18.43 / 19.31 | 3.22× | 85.0 | 612 | 0 | 918 |
| Acme +48 | Worker | 18.59 / 34.63 / 36.76 | 20.39 / 35.99 / 37.38 | 25.78 / 35.62 / 38.15 | 3.54× | 43.2 | 612 | 0 | 1224 |
| Acme +95 | Queue | 3.45 / 6.56 / 7.28 | 4.08 / 7.43 / 8.58 | 4.31 / 7.31 / 8.07 | 2.81× | 226.1 | 612 | 0 | 612 |
| Acme +95 | Detail | 2.33 / 5.07 / 5.34 | 2.81 / 5.79 / 6.16 | 3.28 / 5.71 / 6.09 | 3.31× | 312.4 | 306 | 0 | 306 |
| Acme +95 | Reply | 13.76 / 25.13 / 25.82 | 15.50 / 27.90 / 29.64 | 17.13 / 27.50 / 33.86 | 4.82× | 57.7 | 612 | 0 | 918 |
| Acme +95 | Worker | 25.94 / 40.70 / 46.30 | 30.21 / 48.91 / 50.91 | 35.42 / 50.28 / 54.25 | 4.16× | 31.1 | 612 | 0 | 1224 |
| Idle | Queue | 1.53 / 3.25 / 4.15 | 1.75 / 3.37 / 4.11 | 1.64 / 3.49 / 3.79 | 1.39× | 505.5 | 612 | 0 | 612 |
| Idle | Detail | 0.72 / 1.61 / 1.70 | 0.78 / 1.78 / 2.02 | 0.72 / 1.86 / 2.12 | 1.05× | 1041.2 | 306 | 0 | 306 |
| Idle | Reply | 6.31 / 11.45 / 12.81 | 6.97 / 12.66 / 13.02 | 6.88 / 12.86 / 13.35 | 2.20× | 130.2 | 612 | 0 | 918 |
| Idle | Worker | 10.67 / 18.78 / 20.32 | 12.54 / 21.64 / 22.55 | 12.63 / 21.72 / 24.28 | 1.92× | 75.2 | 612 | 0 | 1224 |
| Busy | Queue | 30.03 / 31.68 / 32.12 | 30.55 / 32.17 / 32.48 | 30.55 / 31.97 / 32.06 | 9.76× | 34.4 | 1499 | 887 | 1499 |
| Busy | Detail | 29.69 / 30.50 / 30.92 | 30.12 / 30.79 / 62.37 | 30.18 / 31.07 / 31.29 | 18.92× | 35.1 | 1192 | 886 | 1192 |
| Busy | Reply | 37.88 / 41.54 / 45.14 | 41.29 / 45.15 / 46.89 | 41.25 / 43.35 / 46.73 | 3.63× | 26.0 | 1499 | 887 | 1805 |
| Busy | Worker | 44.14 / 51.96 / 59.45 | 49.87 / 53.94 / 84.86 | 49.86 / 53.11 / 55.06 | 2.77× | 21.1 | 1516 | 904 | 2926 |
| History | Queue | 2.19 / 4.07 / 4.40 | 2.08 / 4.29 / 4.60 | 1.91 / 4.14 / 4.58 | 1.74× | 410.2 | 612 | 0 | 612 |
| History | Detail | 1.45 / 2.69 / 2.93 | 1.25 / 2.89 / 3.13 | 1.14 / 3.00 / 3.07 | 1.76× | 627.7 | 306 | 0 | 306 |
| History | Reply | 5.23 / 8.85 / 9.62 | 5.49 / 9.99 / 10.35 | 5.64 / 10.02 / 10.30 | 1.70× | 164.6 | 612 | 0 | 918 |
| History | Worker | 10.26 / 16.79 / 19.13 | 11.70 / 17.83 / 19.68 | 13.51 / 18.62 / 27.44 | 1.72× | 79.4 | 612 | 0 | 1224 |
| Attachments | Queue | 2.41 / 4.44 / 5.91 | 2.43 / 4.58 / 4.85 | 2.88 / 4.62 / 4.94 | 1.90× | 353.6 | 612 | 0 | 612 |
| Attachments | Detail | 1.57 / 3.03 / 3.50 | 1.49 / 3.08 / 3.29 | 1.95 / 3.19 / 3.44 | 1.98× | 533.5 | 306 | 0 | 306 |
| Attachments | Reply | 6.60 / 11.25 / 15.45 | 7.50 / 12.08 / 14.09 | 8.71 / 12.88 / 13.65 | 2.16× | 121.5 | 612 | 0 | 918 |
| Attachments | Worker | 13.50 / 22.95 / 26.67 | 15.26 / 24.01 / 24.50 | 17.37 / 26.14 / 30.97 | 2.34× | 60.8 | 612 | 0 | 1224 |

### Worker delay

Time from cycle start to the offline receiver, **within** the Worker times above. Store size is the initial database file, not bytes written during the run.

| Case | Store KiB | A: dispatch p50 / p95 / p99 (ms) | B: dispatch p50 / p95 / p99 (ms) | C: dispatch p50 / p95 / p99 (ms) |
| --- | --- | --- | --- | --- |
| Baseline | 76 | 3.34 / 5.02 / 6.29 | 3.95 / 6.06 / 6.29 | 3.99 / 6.10 / 7.03 |
| Acme +24 | 764 | 7.09 / 11.95 / 12.91 | 7.86 / 12.09 / 13.36 | 7.62 / 12.41 / 13.61 |
| Acme +48 | 1448 | 9.25 / 17.06 / 18.70 | 10.19 / 17.84 / 18.51 | 12.88 / 18.32 / 19.32 |
| Acme +95 | 2720 | 13.19 / 23.19 / 24.20 | 14.81 / 25.30 / 26.25 | 18.06 / 24.83 / 27.32 |
| Idle | 2728 | 5.37 / 9.49 / 10.61 | 6.12 / 10.62 / 11.53 | 6.23 / 11.22 / 11.61 |
| Busy | 2728 | 37.01 / 41.39 / 43.05 | 39.57 / 42.03 / 73.15 | 39.64 / 41.99 / 44.04 |
| History | 184 | 5.31 / 8.65 / 10.36 | 5.87 / 9.33 / 10.20 | 6.82 / 9.82 / 10.33 |
| Attachments | 292 | 6.91 / 11.24 / 14.44 | 7.72 / 11.95 / 12.45 | 8.69 / 13.34 / 15.54 |

## Where each operation spent time and bytes

Arithmetic means over 306 operations. Times in ms; `—` means no such phase or transfer. [Counter boundaries](incident-growth.md#read-a-row) include instrumentation. Read and write open are successful acquisitions, with the exclusive step separated for writers. Retries here are elapsed time, not counts. For detail, Command includes section selection and rendering after snapshot close. Read KiB gives acquisition, company load and total; the first two are subsets of the third. Writes include journal traffic. Heap is cumulative allocation per operation, not peak memory.

| Case | Op | Read open | Write open | Exclusive | Retries | Load | Command | Commit | Heap MiB | Read KiB: open / load / all | Write KiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | Queue | 0.37 | — | — | — | 0.34 | 0.24 | — | 1.81 | 8.6 / 84.0 / 92.6 | — |
| Baseline | Detail | 0.18 | — | — | — | 0.30 | 0.41 | — | 0.99 | 4.3 / 72.0 / 76.3 | — |
| Baseline | Reply | 0.17 | 0.25 | 0.03 | — | 0.33 | 0.10 | 2.98 | 2.25 | 84.6 / 84.0 / 192.6 | 204.1 |
| Baseline | Worker | — | 0.56 | 0.06 | — | 0.60 | 0.13 | 6.26 | 3.91 | 164.6 / 140.0 / 348.7 | 392.3 |
| Acme +24 | Queue | 0.38 | — | — | — | 1.00 | 0.28 | — | 3.68 | 8.6 / 228.0 / 236.6 | — |
| Acme +24 | Detail | 0.18 | — | — | — | 0.89 | 0.50 | — | 2.86 | 4.3 / 216.0 / 220.3 | — |
| Acme +24 | Reply | 0.18 | 1.16 | 0.03 | — | 0.87 | 0.11 | 5.86 | 6.98 | 1272.6 / 232.0 / 1732.6 | 592.6 |
| Acme +24 | Worker | — | 2.41 | 0.06 | — | 1.76 | 0.15 | 11.36 | 13.40 | 2748.6 / 632.0 / 3620.7 | 1161.3 |
| Acme +48 | Queue | 0.42 | — | — | — | 1.66 | 0.29 | — | 5.72 | 8.6 / 372.0 / 380.6 | — |
| Acme +48 | Detail | 0.20 | — | — | — | 1.49 | 0.62 | — | 4.90 | 4.3 / 360.0 / 364.3 | — |
| Acme +48 | Reply | 0.18 | 1.39 | 0.03 | — | 1.44 | 0.12 | 8.21 | 11.71 | 1964.6 / 372.0 / 2720.6 | 840.8 |
| Acme +48 | Worker | — | 3.11 | 0.06 | — | 3.03 | 0.17 | 16.14 | 21.09 | 4132.6 / 808.0 / 5108.7 | 1669.7 |
| Acme +95 | Queue | 0.44 | — | — | — | 2.45 | 0.31 | — | 7.73 | 8.6 / 548.0 / 556.6 | — |
| Acme +95 | Detail | 0.20 | — | — | — | 2.17 | 0.76 | — | 6.91 | 4.3 / 536.0 / 540.3 | — |
| Acme +95 | Reply | 0.19 | 2.34 | 0.03 | — | 2.12 | 0.21 | 11.80 | 16.93 | 4200.6 / 560.0 / 5372.6 | 1285.3 |
| Acme +95 | Worker | — | 4.84 | 0.06 | — | 4.34 | 0.19 | 21.66 | 33.63 | 8532.6 / 1216.0 / 9912.7 | 2406.4 |
| Idle | Queue | 0.43 | — | — | — | 0.42 | 0.28 | — | 1.81 | 8.6 / 84.0 / 92.6 | — |
| Idle | Detail | 0.18 | — | — | — | 0.31 | 0.41 | — | 0.99 | 4.3 / 72.0 / 76.3 | — |
| Idle | Reply | 0.17 | 1.73 | 0.03 | — | 0.35 | 0.11 | 5.12 | 6.48 | 3200.6 / 84.0 / 4456.6 | 304.3 |
| Idle | Worker | — | 3.88 | 0.06 | — | 0.64 | 0.14 | 8.39 | 10.29 | 6524.6 / 168.0 / 7964.7 | 584.7 |
| Busy | Queue | 0.49 | — | — | 26.76 | 0.48 | 0.34 | — | 1.81 | 8.6 / 84.0 / 92.6 | — |
| Busy | Detail | 0.36 | — | — | 26.83 | 0.55 | 0.66 | — | 0.99 | 4.3 / 72.0 / 76.3 | — |
| Busy | Reply | 0.38 | 2.63 | 0.04 | 26.82 | 0.64 | 0.19 | 7.40 | 6.47 | 3244.6 / 84.0 / 4508.6 | 304.3 |
| Busy | Worker | — | 6.40 | 0.10 | 27.88 | 1.03 | 0.23 | 11.38 | 10.98 | 6624.8 / 160.0 / 8072.9 | 604.7 |
| History | Queue | 0.41 | — | — | — | 0.85 | 0.27 | — | 3.54 | 8.6 / 192.0 / 200.6 | — |
| History | Detail | 0.19 | — | — | — | 0.77 | 0.58 | — | 2.90 | 4.3 / 180.0 / 184.3 | — |
| History | Reply | 0.18 | 0.28 | 0.03 | — | 0.77 | 0.11 | 4.49 | 5.79 | 192.6 / 192.0 / 408.6 | 416.4 |
| History | Worker | — | 0.72 | 0.07 | — | 1.63 | 0.16 | 9.71 | 10.39 | 376.6 / 372.0 / 792.7 | 812.7 |
| Attachments | Queue | 0.42 | — | — | — | 1.06 | 0.31 | — | 3.85 | 8.6 / 228.0 / 236.6 | — |
| Attachments | Detail | 0.21 | — | — | — | 0.99 | 0.60 | — | 3.04 | 4.3 / 216.0 / 220.3 | — |
| Attachments | Reply | 0.20 | 0.87 | 0.03 | — | 0.97 | 0.12 | 5.73 | 7.24 | 600.6 / 228.0 / 924.6 | 564.6 |
| Attachments | Worker | — | 1.82 | 0.07 | — | 1.93 | 0.17 | 12.02 | 13.19 | 1240.6 / 520.0 / 1948.7 | 1113.2 |

## Separate observations and unavailable operations

- **Historical v24.** On the same [candidate in #480](https://github.com/martinthommesen/Bloody-OpenMSP/pull/480), warm one-ticket `GetWorkItem` median/p95 was 0.64908/1.06427 ms small, 0.64748/1.03803 ms with other-company growth and 15.13711/20.24734 ms with selected-company growth. The one-item `ListWorkItems` medians were 0.65802, 0.65396 and 15.13773 ms. That was one loopback client and uninstrumented release binaries. The change from 16.16064 to 15.13711 ms compared **builds** with selected growth; it was not the effect of growth. Do not compare those RPC timings directly to whole workspace pages here.
- **Earlier v25, before the ticket snapshot.** The [three earlier runs](https://github.com/martinthommesen/Bloody-OpenMSP/blob/7f97bebfaf36ed59cc271a153fb1dbf80e05db82/docs/verification/incident-growth-results.md) measured [e91b0547](https://github.com/martinthommesen/Bloody-OpenMSP/commit/e91b05476a7d484795018d5844b6cde6c2e3e31e). The requester’s detail used four read transactions. Detail also crossed the slowdown rule at +48; at +95 its p95 was 14.50–15.25 ms. The current one-read result is 5.07–5.79 ms at +95. Other code and the v25 layout also changed between builds. This is not a controlled estimate of the snapshot patch alone.
- **Other workloads.** The [growth source](https://github.com/martinthommesen/Bloody-OpenMSP/blob/31d47268f2337404c417e00129bc8c33152cbc79/handoff/patches/incident-growth.patch) specified counts. The [observation source](https://github.com/martinthommesen/Bloody-OpenMSP/blob/31d47268f2337404c417e00129bc8c33152cbc79/handoff/patches/incident-observations.patch) exercised accounting. Neither supplied these timings. The [loopback burst test](../incident-latency.md) includes scheduled arrivals and waiting for a single listener with two small incidents. Its 100 requests/s result is not a budget for these larger companies. The stored 9M/50M inventory, worker scaling, recovery and cost per outcome in [#654](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654) cannot be extrapolated from these files or generator timings.
- **Durable PostgreSQL on this revision:** queue unavailable, ticket detail unavailable, requester reply unavailable, TMF621 worker cycle unavailable. The [incident drill for #550](record-incident.md) persists a direct operator’s keyed public reply, not this requester’s form. Its [source profile](../../adapters/database/postgres/incident_projection.blood) requires one ticket, one policy and one TMF621 hub per company. The [offline control](../../tests/incident_growth/smoke.blood) checks that even our 25-ticket baseline fails that projection and that [command scope](../../adapters/database/postgres/incidents.blood) refuses the requester. The [worker](../../worker/local/commands.blood) uses v25. A [client preflight](postgres-preflight.md), a changed-record count or a different actor cannot supply these timings. When supported, import the same verified images and repeat the same requests, clock, overlaps, receiver and reconciliation. No PostgreSQL application timing is claimed here.

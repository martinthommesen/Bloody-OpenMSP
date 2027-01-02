# One incident on the local v25 store

**The first consistent slowdown was in the worker commit at +95 monitors, +95 resources, +95 services and 2,280 readings.** Worker p95 rose from the 5.45 to 7.10 ms band to the 18.18 to 20.59 ms band and met the slowdown rule in all nine matched rounds. Reply p95 rose from the 3.21 to 3.78 ms band to the 10.00 to 12.23 ms band at +95 and met the rule in seven of nine rounds. Queue and detail never met both conditions consistently, and neither did the idle neighbor, private history or attachments. No measured operation exceeded 200 ms. This is in-process timing, not a service-level guarantee.

**Recommendation:** start the [host rehearsal](incident-growth.md) at +48 and repeat before planning for +95. Budget for the worker's two commits and the interactive reply, not ticket lookup alone. At +95, commit work took about 60 to 63% of each write path's mean elapsed time. Test changing only the affected records and their evidence before increasing the selected company. Preserve writer validation, authorization, receipts, journal and delivery checks. This experiment does not establish a maximum company size.

## What got slower

- **Reading the larger company.** The first extra page bytes appeared during load, not reader open. At +24, detail load rose from 84 to 236 KiB while opening still read 4.3 KiB. At +95, load took 1.66 ms of the mean 2.44 ms detail, versus 0.60 ms for in-memory checks, selection and rendering together. The largest detail p95 increase at +95 was 1.77 ms across invocations and 2.74 ms in a single matched round.
- **Writing to it.** Additional reads already appeared at writer open. At +24, acquisition reads for the reply rose from 88.6 to 1,200.6 KiB. At +95 the worker spent 9.99 ms of 16.53 ms committing and wrote 2,434.4 KiB per cycle. The reply spent 5.91 ms of 9.37 ms committing and wrote 1,289.3 KiB. The successful exclusive step took just 0.04 and 0.02 ms respectively.
- **Large idle neighbor.** Queue and detail read and allocated exactly the baseline amounts. Reply acquisition reads rose from 88.6 to 3,400.6 KiB despite the unchanged 96 KiB load. The ordinary bsqlite writer validates the database during open. Moving unrelated data out of the selected company did not remove this cost or all the extra commit work. None of the four idle operations met the slowdown rule in any round.
- **Same neighbor writing.** Compared with idle, queue, detail and reply crossed the slowdown rule in all nine rounds; the worker crossed in eight of nine. Failed opens plus backoff cost 12.29 to 12.55 ms on average, about 89% of queue time and 93% of detail time. Busy worker p95 ranged from 20.51 to 21.39 ms. This is one deliberately overlapping write per operation, not a contention curve.
- **Private history or files.** Both increased page load bytes and rewrite cost without changing the returned pages. Detail load rose to 192 KiB for notes and 228 KiB for files. Neither met the slowdown rule consistently across all rounds; each crossed in at most two of nine rounds for any operation. The attachment case varies small files and metadata together, not large-object transfer.

## Slowdown check

Number of the nine matched rounds where p95 was at least double the control **and** at least 5 ms slower. Each round has 34 observations per case and operation; the control is the same round's baseline, except Busy uses Idle. A consistent signal requires nine of nine. At Acme +48, reply added 3.82 to 4.69 ms and the worker met the rule in five of nine rounds. At Acme +95, the smallest increases were 10.54 ms for the worker and 3.24 ms for a non-crossing reply round.

| Case | Queue | Detail | Reply | Worker |
| --- | --- | --- | --- | --- |
| Acme +24 | 0 | 0 | 2 | 2 |
| Acme +48 | 0 | 0 | 0 | 5 |
| Acme +95 | 0 | 0 | 7 | 9 |
| Idle | 0 | 0 | 0 | 0 |
| Busy | 9 | 9 | 9 | 8 |
| History | 0 | 0 | 1 | 0 |
| Attachments | 0 | 0 | 1 | 2 |

## Reproduction record

On 2 January 2027, run A and two fresh-process repeats B and C used [02df3e2a](https://github.com/martinthommesen/Bloody-OpenMSP/commit/02df3e2a59bcf57c57c6441fcf58aee02bbd5a4d), a workflow-only commit over application tree [6d7394f5](https://github.com/martinthommesen/Bloody-OpenMSP/commit/6d7394f551fe3c7a25de3abd65884095343cb808). The [measurement plan and commands](incident-growth.md#reproduce-the-comparison) are in that commit. Native release, Blood 0.0.23 `304e45c1`, store vintage `ce5d0f30`, [locked](../../package.lock) bsqlite 0.1.0 `f3fc22cb`, clang 21.1.8, OpenSSL 3.5.5. GitHub Actions hosted `ubuntu-26.04` runner image `ubuntu26/20261220.41`, Ubuntu 26.04.1 LTS, Linux 7.0.0-1024-azure x86-64, four vCPUs, 16,759,398,400 bytes RAM, 3,221,221,376 bytes swap with none used, local temporary files. No competing build or load generator ran in the job; host contention and physical storage were not controlled. The measurement step of the [hosted run](https://github.com/martinthommesen/Bloody-OpenMSP/actions/runs/53285951680) took 6 minutes 16 seconds for package fetch, checks, the release build and three trials.

Each invocation regenerated the seven [source images](incident-growth.md#what-stays-fixed), used seed `627554`, one foreground journey at a time, one worker cycle per journey and no additional writer except in Busy. Each had three rounds of one warmup and 34 recorded journeys per case. Trial loops took 39.927, 39.581 and 39.169 seconds including checks and warmups, excluding build and fixture generation.

Each case/operation had **306 offered, accepted and completed**, zero timed out, failed, refused, missing or unresolved. Across 2,448 measured journeys, all 9,792 operations passed; 2,448 public replies, 2,448 creation deliveries and 1,224 West appends reconciled. An additional 72 warmup journeys passed and are excluded. The measured operations made 19,599 acquisition attempts: 17,136 successful transactions and 2,463 retries, all retries in Busy. They opened the main file 27,556 times. These are application outcomes, not network timeout observations.

The [96 numeric summaries](../../evidence/incident-growth/runs.tsv) preserve one row per run, case and operation. Use the three `round_*_p95_ns` columns for the matched comparisons. Dispatch percentiles are blank outside the worker. From `elapsed_ns` onward the columns are sums over 102 operations, not per-call values. The [report tool](../../evidence/incident-growth/report.py) validates these rows, their arithmetic and the slowdown matrix; the [previous evidence](../../evidence/incident-growth/runs-20270101.tsv) from 1 January is retained for comparison.

## Latency and throughput

Each set of percentiles describes 102 samples from one invocation; p99 is the 101st, so it is sensitive to a few observations. A, B and C are in execution order, not ranked by speed. Percentiles are not pooled across processes. Ratios use unrounded A p95 against baseline except **Busy versus Idle**. Ops/s uses all 306 completions divided by their summed active seconds. The Opens column includes retries. Main FDs gives the number of successful main-file descriptor opens, including writer header checks. In quiet cases the four operations took 2/1/2/2 transactions but 2/1/3/4 descriptor opens per journey.

| Case | Operation | A: p50 / p95 / p99 (ms) | B: p50 / p95 / p99 (ms) | C: p50 / p95 / p99 (ms) | p95 ratio A | Ops/s | Opens | Retries | Main FDs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | Queue | 1.33 / 1.40 / 1.48 | 1.34 / 1.40 / 1.93 | 1.34 / 1.39 / 1.44 | n/a | 741.5 | 612 | 0 | 612 |
| Baseline | Detail | 0.76 / 0.81 / 0.91 | 0.76 / 0.80 / 1.06 | 0.77 / 0.79 / 0.83 | n/a | 1298.0 | 306 | 0 | 306 |
| Baseline | Reply | 2.59 / 3.78 / 7.02 | 2.60 / 3.26 / 8.08 | 2.61 / 3.21 / 4.41 | n/a | 330.1 | 612 | 0 | 918 |
| Baseline | Worker | 4.29 / 7.10 / 9.11 | 4.32 / 5.87 / 7.40 | 4.35 / 5.45 / 9.39 | n/a | 196.7 | 612 | 0 | 1224 |
| Acme +24 | Queue | 1.84 / 1.94 / 2.14 | 1.86 / 1.95 / 2.61 | 1.86 / 1.95 / 2.11 | 1.38× | 534.2 | 612 | 0 | 612 |
| Acme +24 | Detail | 1.28 / 1.36 / 1.54 | 1.28 / 1.33 / 1.79 | 1.28 / 1.33 / 1.36 | 1.67× | 772.2 | 306 | 0 | 306 |
| Acme +24 | Reply | 4.72 / 6.04 / 10.73 | 4.69 / 5.96 / 9.20 | 4.65 / 5.14 / 6.18 | 1.60× | 201.7 | 612 | 0 | 918 |
| Acme +24 | Worker | 8.32 / 9.09 / 10.82 | 8.36 / 10.51 / 11.44 | 8.23 / 10.03 / 11.69 | 1.28× | 117.8 | 612 | 0 | 1224 |
| Acme +48 | Queue | 2.35 / 2.51 / 2.62 | 2.36 / 2.51 / 3.44 | 2.36 / 2.51 / 3.50 | 1.79× | 418.2 | 612 | 0 | 612 |
| Acme +48 | Detail | 1.80 / 1.88 / 2.00 | 1.80 / 1.86 / 2.64 | 1.80 / 1.86 / 2.48 | 2.31× | 549.2 | 306 | 0 | 306 |
| Acme +48 | Reply | 6.34 / 7.60 / 12.31 | 6.37 / 7.90 / 9.07 | 6.33 / 7.67 / 12.02 | 2.01× | 152.8 | 612 | 0 | 918 |
| Acme +48 | Worker | 11.43 / 14.27 / 15.64 | 11.43 / 16.15 / 18.57 | 11.31 / 13.63 / 16.02 | 2.01× | 84.9 | 612 | 0 | 1224 |
| Acme +95 | Queue | 3.00 / 3.25 / 3.46 | 3.00 / 3.21 / 4.42 | 2.99 / 3.14 / 3.26 | 2.31× | 329.3 | 612 | 0 | 612 |
| Acme +95 | Detail | 2.42 / 2.58 / 2.64 | 2.41 / 2.51 / 3.63 | 2.40 / 2.49 / 2.69 | 3.17× | 410.4 | 306 | 0 | 306 |
| Acme +95 | Reply | 9.16 / 10.00 / 10.23 | 9.14 / 12.23 / 16.03 | 9.05 / 10.84 / 14.41 | 2.64× | 106.7 | 612 | 0 | 918 |
| Acme +95 | Worker | 16.23 / 20.59 / 21.72 | 16.11 / 18.18 / 20.11 | 15.96 / 18.65 / 21.50 | 2.90× | 60.5 | 612 | 0 | 1224 |
| Idle | Queue | 1.38 / 1.46 / 1.88 | 1.38 / 1.47 / 1.56 | 1.38 / 1.46 / 1.50 | 1.04× | 718.7 | 612 | 0 | 612 |
| Idle | Detail | 0.78 / 0.82 / 1.01 | 0.78 / 0.83 / 0.84 | 0.78 / 0.81 / 0.82 | 1.01× | 1272.2 | 306 | 0 | 306 |
| Idle | Reply | 4.50 / 4.99 / 5.67 | 4.51 / 6.29 / 8.51 | 4.45 / 4.97 / 6.82 | 1.32× | 215.2 | 612 | 0 | 918 |
| Idle | Worker | 7.06 / 9.58 / 11.39 | 7.09 / 8.56 / 9.25 | 6.99 / 7.64 / 8.05 | 1.35× | 138.2 | 612 | 0 | 1224 |
| Busy | Queue | 13.70 / 13.87 / 13.98 | 13.71 / 13.88 / 13.99 | 13.69 / 13.86 / 13.95 | 9.50× | 72.4 | 1226 | 614 | 1226 |
| Busy | Detail | 13.07 / 13.24 / 13.34 | 13.09 / 13.32 / 29.33 | 13.08 / 13.30 / 29.40 | 16.11× | 74.2 | 925 | 619 | 925 |
| Busy | Reply | 17.10 / 18.56 / 33.52 | 17.18 / 17.63 / 20.93 | 17.03 / 18.49 / 21.30 | 3.72× | 57.4 | 1227 | 615 | 1533 |
| Busy | Worker | 19.71 / 21.06 / 24.39 | 19.76 / 21.39 / 24.32 | 19.63 / 20.51 / 24.23 | 2.20× | 49.9 | 1227 | 615 | 2452 |
| History | Queue | 1.76 / 1.84 / 1.90 | 1.77 / 1.93 / 2.60 | 1.77 / 1.86 / 2.49 | 1.31× | 558.3 | 612 | 0 | 612 |
| History | Detail | 1.26 / 1.32 / 1.37 | 1.26 / 1.35 / 1.72 | 1.26 / 1.32 / 1.75 | 1.62× | 785.0 | 306 | 0 | 306 |
| History | Reply | 3.74 / 5.24 / 9.44 | 3.76 / 4.34 / 5.39 | 3.74 / 4.68 / 8.10 | 1.38× | 254.4 | 612 | 0 | 918 |
| History | Worker | 6.59 / 7.66 / 12.86 | 6.57 / 8.48 / 9.78 | 6.53 / 7.25 / 9.62 | 1.08× | 147.1 | 612 | 0 | 1224 |
| Attachments | Queue | 1.88 / 2.00 / 2.64 | 1.89 / 1.98 / 2.62 | 1.88 / 1.97 / 2.74 | 1.42× | 523.5 | 612 | 0 | 612 |
| Attachments | Detail | 1.32 / 1.41 / 1.81 | 1.32 / 1.38 / 1.57 | 1.32 / 1.37 / 1.91 | 1.73× | 747.9 | 306 | 0 | 306 |
| Attachments | Reply | 4.35 / 5.71 / 10.70 | 4.30 / 4.78 / 5.17 | 4.26 / 4.75 / 6.43 | 1.51× | 223.3 | 612 | 0 | 918 |
| Attachments | Worker | 7.88 / 10.78 / 13.79 | 7.82 / 10.12 / 11.53 | 7.76 / 10.66 / 13.37 | 1.52× | 121.9 | 612 | 0 | 1224 |

### Worker delay

Time from cycle start to the offline receiver, **within** the Worker times above. Store size is the initial database file, not bytes written during the run.

| Case | Store KiB | A: dispatch p50 / p95 / p99 (ms) | B: dispatch p50 / p95 / p99 (ms) | C: dispatch p50 / p95 / p99 (ms) |
| --- | --- | --- | --- | --- |
| Baseline | 80 | 2.20 / 3.06 / 6.77 | 2.19 / 2.62 / 4.54 | 2.19 / 2.58 / 3.16 |
| Acme +24 | 768 | 4.21 / 4.48 / 4.87 | 4.21 / 5.47 / 7.48 | 4.15 / 4.74 / 6.04 |
| Acme +48 | 1456 | 5.73 / 6.26 / 7.81 | 5.72 / 7.72 / 12.90 | 5.69 / 6.76 / 8.95 |
| Acme +95 | 2724 | 8.13 / 10.55 / 11.93 | 8.09 / 8.71 / 10.57 | 8.02 / 10.15 / 12.29 |
| Idle | 2732 | 3.55 / 4.26 / 6.00 | 3.57 / 3.96 / 5.10 | 3.51 / 3.91 / 4.01 |
| Busy | 2732 | 16.09 / 16.92 / 20.24 | 16.08 / 16.96 / 20.34 | 16.04 / 16.66 / 20.62 |
| History | 188 | 3.32 / 3.56 / 3.98 | 3.33 / 4.33 / 6.16 | 3.30 / 3.59 / 4.28 |
| Attachments | 296 | 3.90 / 6.84 / 8.82 | 3.88 / 5.12 / 7.17 | 3.85 / 4.39 / 6.03 |

## Where each operation spent time and bytes

Arithmetic means over 306 operations. Times in ms; `n/a` means no such phase or transfer. [Counter boundaries](incident-growth.md#read-a-row) include instrumentation. Read and write open are successful acquisitions, with the exclusive step separated for writers. Retries here are elapsed time, not counts. For detail, Command includes section selection and rendering after snapshot close. Read KiB gives acquisition, company load and total; the first two are subsets of the third. Writes include journal traffic. Heap is cumulative allocation per operation, not peak memory.

| Case | Op | Read open | Write open | Exclusive | Retries | Load | Command | Commit | Heap MiB | Read KiB: open / load / all | Write KiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | Queue | 0.25 | n/a | n/a | n/a | 0.28 | 0.14 | n/a | 1.67 | 8.6 / 96.0 / 104.6 | n/a |
| Baseline | Detail | 0.12 | n/a | n/a | n/a | 0.25 | 0.35 | n/a | 1.06 | 4.3 / 84.0 / 88.3 | n/a |
| Baseline | Reply | 0.12 | 0.18 | 0.02 | n/a | 0.28 | 0.08 | 2.24 | 2.35 | 88.6 / 96.0 / 208.6 | 212.2 |
| Baseline | Worker | n/a | 0.40 | 0.03 | n/a | 0.49 | 0.10 | 3.98 | 4.07 | 176.6 / 176.0 / 400.7 | 412.3 |
| Acme +24 | Queue | 0.25 | n/a | n/a | n/a | 0.73 | 0.15 | n/a | 3.78 | 8.6 / 248.0 / 256.6 | n/a |
| Acme +24 | Detail | 0.13 | n/a | n/a | n/a | 0.70 | 0.42 | n/a | 3.16 | 4.3 / 236.0 / 240.3 | n/a |
| Acme +24 | Reply | 0.12 | 0.55 | 0.02 | n/a | 0.73 | 0.08 | 3.27 | 7.56 | 1200.6 / 248.0 / 1668.6 | 600.6 |
| Acme +24 | Worker | n/a | 1.22 | 0.03 | n/a | 1.40 | 0.11 | 5.49 | 13.47 | 2776.6 / 700.0 / 3708.7 | 1185.3 |
| Acme +48 | Queue | 0.26 | n/a | n/a | n/a | 1.17 | 0.15 | n/a | 5.68 | 8.6 / 396.0 / 404.6 | n/a |
| Acme +48 | Detail | 0.13 | n/a | n/a | n/a | 1.15 | 0.50 | n/a | 5.06 | 4.3 / 384.0 / 388.3 | n/a |
| Acme +48 | Reply | 0.12 | 0.67 | 0.02 | n/a | 1.17 | 0.09 | 4.22 | 11.94 | 1908.6 / 396.0 / 2680.6 | 852.8 |
| Acme +48 | Worker | n/a | 1.53 | 0.03 | n/a | 2.26 | 0.11 | 7.47 | 21.27 | 4216.6 / 844.0 / 5228.7 | 1685.7 |
| Acme +95 | Queue | 0.26 | n/a | n/a | n/a | 1.70 | 0.15 | n/a | 8.61 | 8.6 / 576.0 / 584.6 | n/a |
| Acme +95 | Detail | 0.13 | n/a | n/a | n/a | 1.66 | 0.60 | n/a | 7.99 | 4.3 / 564.0 / 568.3 | n/a |
| Acme +95 | Reply | 0.12 | 1.15 | 0.02 | n/a | 1.66 | 0.15 | 5.91 | 19.55 | 4132.6 / 576.0 / 5312.6 | 1289.3 |
| Acme +95 | Worker | n/a | 2.50 | 0.04 | n/a | 3.30 | 0.13 | 9.99 | 34.80 | 8756.6 / 1288.0 / 10208.7 | 2434.4 |
| Idle | Queue | 0.26 | n/a | n/a | n/a | 0.28 | 0.14 | n/a | 1.67 | 8.6 / 96.0 / 104.6 | n/a |
| Idle | Detail | 0.13 | n/a | n/a | n/a | 0.25 | 0.36 | n/a | 1.06 | 4.3 / 84.0 / 88.3 | n/a |
| Idle | Reply | 0.12 | 1.09 | 0.02 | n/a | 0.29 | 0.08 | 2.93 | 6.57 | 3400.6 / 96.0 / 4660.6 | 308.3 |
| Idle | Worker | n/a | 2.26 | 0.03 | n/a | 0.49 | 0.10 | 4.24 | 10.43 | 6840.6 / 212.0 / 8308.7 | 604.7 |
| Busy | Queue | 0.30 | n/a | n/a | 12.29 | 0.32 | 0.16 | n/a | 1.67 | 8.6 / 88.0 / 96.6 | n/a |
| Busy | Detail | 0.16 | n/a | n/a | 12.55 | 0.30 | 0.40 | n/a | 1.06 | 4.3 / 88.0 / 92.3 | n/a |
| Busy | Reply | 0.16 | 1.21 | 0.02 | 12.34 | 0.32 | 0.09 | 3.12 | 6.58 | 3592.6 / 96.0 / 4860.6 | 380.5 |
| Busy | Worker | n/a | 2.42 | 0.04 | 12.36 | 0.51 | 0.11 | 4.47 | 11.73 | 6820.8 / 200.0 / 8292.9 | 632.8 |
| History | Queue | 0.26 | n/a | n/a | n/a | 0.63 | 0.15 | n/a | 3.18 | 8.6 / 204.0 / 212.6 | n/a |
| History | Detail | 0.13 | n/a | n/a | n/a | 0.60 | 0.50 | n/a | 2.75 | 4.3 / 192.0 / 196.3 | n/a |
| History | Reply | 0.12 | 0.20 | 0.02 | n/a | 0.63 | 0.09 | 2.72 | 5.67 | 196.6 / 204.0 / 424.6 | 428.4 |
| History | Worker | n/a | 0.44 | 0.03 | n/a | 1.18 | 0.11 | 4.84 | 10.79 | 392.6 / 408.0 / 848.7 | 844.8 |
| Attachments | Queue | 0.25 | n/a | n/a | n/a | 0.74 | 0.15 | n/a | 3.90 | 8.6 / 240.0 / 248.6 | n/a |
| Attachments | Detail | 0.13 | n/a | n/a | n/a | 0.71 | 0.46 | n/a | 3.29 | 4.3 / 228.0 / 232.3 | n/a |
| Attachments | Reply | 0.12 | 0.32 | 0.02 | n/a | 0.73 | 0.09 | 3.00 | 7.53 | 432.6 / 240.0 / 768.6 | 572.6 |
| Attachments | Worker | n/a | 0.70 | 0.04 | n/a | 1.40 | 0.11 | 5.69 | 13.70 | 1248.6 / 552.0 / 1992.7 | 1133.2 |

## Separate observations and unavailable operations

- **Historical v24.** On the same [candidate in #480](https://github.com/martinthommesen/Bloody-OpenMSP/pull/480), warm one-ticket `GetWorkItem` median/p95 was 0.64908/1.06427 ms small, 0.64748/1.03803 ms with other-company growth and 15.13711/20.24734 ms with selected-company growth. The one-item `ListWorkItems` medians were 0.65802, 0.65396 and 15.13773 ms. That was one loopback client and uninstrumented release binaries. The change from 16.16064 to 15.13711 ms compared **builds** with selected growth; it was not the effect of growth. Do not compare those RPC timings directly to whole workspace pages here.
- **Earlier v25, before the queue index.** The [1 January measurement](https://github.com/martinthommesen/Bloody-OpenMSP/blob/e1e2f52bca390a98fd04dc81d48dc0a654e99985/docs/verification/incident-growth-results.md) on [5015c60f](https://github.com/martinthommesen/Bloody-OpenMSP/commit/5015c60f282e318a8a503a998a99f88a94a3a36b) and its [evidence](../../evidence/incident-growth/runs-20270101.tsv) found reply and worker crossed the slowdown rule at +48 in all nine rounds, with reply p95 16.78 to 18.43 ms and worker 34.63 to 35.99 ms. Queue and detail did not cross even at +95. The current baseline includes the [#735](https://github.com/martinthommesen/Bloody-OpenMSP/issues/629) incident index keys (baseline file 80 KiB versus 76 KiB) and ran on a different CPU, OS and compiler. Do not attribute the lower write times to the queue index alone.
- **Earlier v25, before the ticket snapshot.** The [three earlier runs](https://github.com/martinthommesen/Bloody-OpenMSP/blob/7f97bebfaf36ed59cc271a153fb1dbf80e05db82/docs/verification/incident-growth-results.md) measured [e91b0547](https://github.com/martinthommesen/Bloody-OpenMSP/commit/e91b05476a7d484795018d5844b6cde6c2e3e31e). The requester's detail used four read transactions. Detail also crossed the slowdown rule at +48; at +95 its p95 was 14.50 to 15.25 ms. The current one-read result is 2.49 to 2.58 ms at +95. Other code and the v25 layout also changed between builds. This is not a controlled estimate of the snapshot patch alone.
- **Other workloads.** The [growth source](https://github.com/martinthommesen/Bloody-OpenMSP/blob/31d47268f2337404c417e00129bc8c33152cbc79/handoff/patches/incident-growth.patch) specified counts. The [observation source](https://github.com/martinthommesen/Bloody-OpenMSP/blob/31d47268f2337404c417e00129bc8c33152cbc79/handoff/patches/incident-observations.patch) exercised accounting. Neither supplied these timings. The [loopback burst test](../incident-latency.md) includes scheduled arrivals and waiting for a single listener with two small incidents. Its 100 requests/s result is not a budget for these larger companies. The stored 9M/50M inventory, worker scaling, recovery and cost per outcome in [#654](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654) cannot be extrapolated from these files or generator timings.
- **Durable PostgreSQL on this revision:** queue unavailable, ticket detail unavailable, requester reply unavailable, TMF621 worker cycle unavailable. [#550](https://github.com/martinthommesen/Bloody-OpenMSP/issues/550) closed with a direct operator's keyed public reply and resolution drill on one ticket, one policy and one TMF621 hub per company; it does not support this requester's form, the 25-ticket image or the worker cycle. The [offline control](../../tests/incident_growth/smoke.blood) checks that the baseline image fails that profile and that requester plus queue, detail and delivery operations are refused. The [worker](../../worker/local/commands.blood) uses v25. A [client preflight](postgres-preflight.md), a changed-record count or a different actor cannot supply these timings. When supported, import the same verified images and repeat the same requests, clock, overlaps, receiver and reconciliation. No PostgreSQL application timing is claimed here.

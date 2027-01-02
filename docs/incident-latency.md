# Size a local incident workspace

**For this host and two small incidents, budget a five-second burst at 60 foreground requests/s plus 40 neighboring replies/s.** That is 20 queue opens, 20 detail views and 20 replies per second for A while B submits pairs of updates. This was the highest tested busy rate where every operation met the proposed 200 ms p95 in all three sweeps. All 1,500 busy offers at that setting finished within 200 ms. This is a starting point for a local trial, not a sustained service guarantee or a minimum hardware specification.

## What the other company changes

First sweep at that setting, with exactly the same A schedule. Counts are **offered / completed / timed out / failed / unresolved**. Times are milliseconds. Throughput includes the drain after the last scheduled round. The two runs took 5.000 and 5.032 seconds; 192 of A's 300 calls overlapped a B call in the busy run.

| Run and operation | Counts | End-to-end p50 / p95 / p99 | Client p95 | Command p95 | Completed/s | Mean handler / sync ms | Allocated MiB/call |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Quiet · queue | 100 / 100 / 0 / 0 / 0 | 2.63 / 3.84 / 3.99 | 3.75 | 2.45 | 20.00 | 2.15 / 0 | 1.69 |
| Quiet · detail | 100 / 100 / 0 / 0 / 0 | 5.78 / 9.73 / 10.47 | 9.64 | 7.80 | 20.00 | 5.35 / 0 | 7.10 |
| Quiet · reply | 100 / 100 / 0 / 0 / 0 | 7.23 / 12.77 / 14.39 | 12.68 | 11.71 | 20.00 | 7.34 / 2.73 | 3.59 |
| Busy · queue | 100 / 100 / 0 / 0 / 0 | 12.38 / 48.27 / 65.01 | 48.19 | 1.65 | 19.87 | 1.74 / 0 | 1.67 |
| Busy · detail | 100 / 100 / 0 / 0 / 0 | 9.32 / 48.65 / 54.17 | 48.55 | 7.16 | 19.87 | 4.85 / 0 | 6.95 |
| Busy · reply | 100 / 100 / 0 / 0 / 0 | 18.23 / 47.61 / 50.65 | 47.52 | 15.29 | 19.87 | 9.06 / 3.28 | 4.71 |
| Busy · B reply | 200 / 200 / 0 / 0 / 0 | 21.97 / 51.48 / 62.81 | 51.36 | 17.04 | 39.74 | 9.89 / 3.38 | 5.43 |

Listener CPU rose from 27.3% to 56.6% of one logical CPU. Process peak RSS was 34.8 then 38.0 MiB. From a 36 KiB main file, the quiet store grew to 328 KiB and the busy one to 892 KiB. The quiet run saved 100 measured replies, the busy one 100 for A and 200 for B, on top of five warm-up replies in each.

## Where the target broke

Each p95 cell lists **the slowest of A's three operation p95s** in sweeps 1 / 2 / 3, not a pooled percentile. Offered rates are scheduled, not an assertion of wire throughput. The last two columns cover both companies in the busy run.

| Period ms | Offered/s A + B | Quiet p95 ms | Busy p95 ms | Busy completed/s | Pending at cutoff |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 30 + 20 | 15 / 13 / 15 | 35 / 27 / 38 | 50 / 50 / 50 | 0 / 0 / 0 |
| 60 | 50 + 33.3 | 12 / 13 / 11 | 53 / 44 / 36 | 83 / 83 / 83 | 1 / 0 / 2 |
| 50 | 60 + 40 | 13 / 12 / 15 | 49 / 47 / 44 | 99 / 100 / 99 | 4 / 3 / 4 |
| 40 | 75 + 50 | 13 / 11 / 10 | 52 / 88 / 262 | 124 / 121 / 115 | 5 / 12 / 31 |
| 35 | 85.7 + 57.1 | 11 / 11 / 14 | 195 / 202 / 473 | 133 / 132 / 123 | 27 / 28 / 53 |
| 30 | 100 + 66.7 | 10 / 11 / 14 | 567 / 829 / 590 | 136 / 126 / 136 | 68 / 92 / 74 |
| 10 | 300 + 200 | 240 / 224 / 391 | 1,866 / n/a / n/a | 163 / 127 / 125 | 267 / 299 / 305 |

**The first limit was time on the single listener.** At 125 scheduled requests/s the third busy run missed the target for queue (251 ms), detail (251 ms) and reply (262 ms); their command p95s were only 1.85, 5.90 and 14.74 ms. All 500 calls had started by the four-second cutoff. Dispatch p95 stayed below 0.5 ms, but A waited 244 to 250 ms at p95 from client call to handler entry. In the [matched trace](../evidence/incident-latency/crossover.tsv), handler intervals never overlap. They occupy 96.6% of the last two scheduled seconds. Replies consumed 82% of all handler time. Storage sync alone took 24% of the run; this does not establish independent disk or host CPU exhaustion.

At 143/s B missed in all three runs, and A missed in two. By 167/s the listener was saturated in every busy run: handlers occupied 90 to 91% of the full interval including drain, only 126 to 136 requests/s completed and 68 to 92 remained pending after three seconds. At 500/s all 80 clients were in flight together and dispatch p95 itself exceeded a second. That point measures **client and server overload**, not a server-only ceiling. Quiet runs met the target at 100/s but not at 300/s. Rates between tested points, longer bursts, larger histories and other mixes are unqualified. Replay on the intended host before increasing the budget or changing the mix.

### Did the replies arrive?

Across 42 runs, **16,666 of 16,800 offers completed within two seconds**. None failed or remained unresolved after drain. All 134 timeouts occurred in the three 500/s busy runs. Here are their counts and end-to-end p95s in sweep order. `n/a` means there were too few completions for the rank, not zero latency.

| Operation | Offered each | Completed | Timed out | Failed / unresolved each | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Queue | 100 | 100 / 88 / 87 | 0 / 12 / 13 | 0 / 0 | 1,857 / n/a / n/a |
| Detail | 100 | 99 / 88 / 87 | 1 / 12 / 13 | 0 / 0 | 1,858 / n/a / n/a |
| Reply | 100 | 98 / 87 / 86 | 2 / 13 / 14 | 0 / 0 | 1,866 / n/a / n/a |
| B reply | 200 | 198 / 175 / 173 | 2 / 25 / 27 | 0 / 0 | 1,852 / n/a / n/a |

All 8,400 measured reply redirects matched distinct saved entries within their runs and the right requester's history, including **83 timed-out writes**. The other 51 timeouts were reads. The 210 warm-up writes also reconciled and are excluded from these counts. A late response is not evidence that a write failed; check the original receipt before deciding whether to retry.

## Reproduce the comparison

Use a disposable Linux checkout of [the measured revision](https://github.com/martinthommesen/Bloody-OpenMSP/tree/462dd9fc8e9cbbe4b3d086e276694438ab8f325e) with [its pinned toolchain](development.md) and locked dependencies. No service, customer database, credentials or external endpoint are needed. The [trial](../tests/incident_latency/trial.blood) creates a private temporary directory and binds `127.0.0.1:0` for each run. Keep other jobs off the host.

| Setting | 1 January 2027 measurement |
| --- | --- |
| Host | KVM, Ubuntu 24.04, Linux 6.1.158+, AMD EPYC x86-64, 4 vCPUs (2 cores × 2 threads), 16,401,964 KiB RAM |
| Storage | `/tmp` on a 64 GiB ext4 root volume; one local `openmsp/v25/aes-256-gcm` database shared by both companies, [bsqlite 0.1.0](../package.lock) |
| Build | Blood 0.0.23 (`304e45c1`, store vintage `ce5d0f30`), native release, Clang 18.1.3, OpenSSL 3.5.10 |
| Load | One synchronous HTTP listener; at most 48 A and 32 B client tasks in the same process. `BLOOD_THREADS` sizes the task pool, not the machine or a pool of application servers. |

From the repository root in Bash, run the controls first. The timing test does **no measurement** without an explicit period. Use 5 to 500 integer milliseconds; a shorter period offers more work. For one pair, use just `100` in the inner loop and `1` in the outer loop.

```bash
set -eu
umask 077
export BLOOD_NO_VERDICT_CACHE=1
unset OPENMSP_TEST_INCIDENT_LATENCY_MS
blood test tests/state/incident_latency.blood tests/incident_latency --engine native --show-output
export BLOOD_THREADS=84
results=$(mktemp -d)
printf 'Results: %s\n' "$results"
for sweep in 1 2 3; do
  for period in 100 60 50 40 35 30 10; do
    log="$results/$sweep-$period.log"
    OPENMSP_TEST_INCIDENT_LATENCY_MS=$period \
      blood test tests/incident_latency/trial.blood -k 'trial: measure matched incident' \
        --engine native --release --show-output --timeout 600 >"$log" 2>&1
    grep '^INCIDENT_RUN=' "$log" | cut -d= -f2-
  done
done
```

Require one executed test, two `INCIDENT_RUN=` summaries (quiet, then busy) and respectively 300 and 500 `INCIDENT_SAMPLE=` records per log. The [run summaries](../evidence/incident-latency/runs.jsonl) retain the JSON after `INCIDENT_RUN=` in loop order, one run per line. Compare `period_ns`, `foreground_plan` and `operations` within each pair. `verified` checks evidence, **not** the latency target. Keep failed runs and any partial output for diagnosis; never treat a missing run as a pass.

The crossover trace is the third sweep at 40 ms (summary lines 35 to 36), sorted by due time within each mode. Subtract the first due time of each run from all timestamps. `started_ns` and `finished_ns` bound handler work; `entry_id` is the reconciled synthetic reply ID or `-` for reads. For the final two seconds, clip each handler interval to [2 s, 4 s], sum its nonnegative duration and divide by 2 s.

### What stays the same

1. [Seed 554](../tests/incident_latency/fixture.blood) names two companies (`acme` = A, `west` = B), each with one operator, one requester and a distinct incident displayed as `INC-1`. One public reply marker derives from the seed, company and index. Credentials, form keys, record IDs, OS scheduling and clocks are fresh, not seeded.
2. In each new store, sign in both operators and fetch 105 A and 200 B detail forms for independent CSRF-protected submissions, even when B will be idle. Warm up with five serial A queue/detail/reply rounds (15 requests, five saved replies). Setup, warm-up and post-run checks are untimed.
3. [Schedule](../tests/incident_latency/client.blood) 100 rounds at a fixed period **P**. Each round offers A's `GET /app/queue?tenant=acme` at the start, `GET /app/item?tenant=acme&id=INC-1` one third in and `POST /app/item` two thirds in. A reply ends at the full `303` response, not a subsequent page load. No retries. In the busy run only, B submits two public replies together each round, rotating their due time across the three A operations. At P = 100 ms this is 30 A requests/s plus 20 B requests/s for 10 seconds.
4. Do not wait for the previous response to set the next due time. The plan digest covers A's operation, index and relative due time. `overlap` counts A client intervals intersecting at least one committed B request; it must be positive in a busy run. `peak_in_flight` counts simultaneous client calls. The caps can defer actual sends: report dispatch lag rather than claiming that a saturated server received every offer on schedule.

### What counts

The [client](../tests/listener_evidence.blood) opens a new HTTP/1.1 connection for each call, reads through EOF and parses a bounded response (1 MiB, 5 s socket deadline). It uses a monotonic clock shared with the [test-only server instrumentation](../tests/incident_latency/instrument.blood).

| Field | Interval |
| --- | --- |
| `scheduled_ns` | Due time through complete client response. Compare **this** p95 with 200 ms inclusive. |
| `dispatch_ns`, `client_ns` | Due to actual call, then call through request encoding, connection, transmission, response parsing and close. |
| `to_handler_ns` | Client call to application handler entry, including transport, waiting and request parsing. Not a pure queue timer. |
| `command_ns` | Sum of [transaction windows](../adapters/database/transactions.blood) inside `Web`: first store existence check to main database handle close, including store reads, command work and any commit. At the measured revision expect 2 windows for queue, 6 for detail and 2 per reply. With the operator sign-in check and ticket read snapshot, expect 3 windows for queue, 1 for detail and 3 per reply; the recorded measurements above remain at the pinned revision. Excludes initial scope resolution, return tail and page rendering. |

The wrappers add overhead in both modes. Handler wall time, time in file and directory sync calls, response body length and cumulative handler-thread heap bytes are totals per operation, including metered late calls. Heap allocation is not live memory. `listener_cpu_ns` is the change in Linux thread runtime (`/proc/thread-self/schedstat`) between the first and last measured handler, not total host CPU. `peak_rss_bytes` is the whole test process high-water mark, including clients, preparation, verification and any preceding run. Store sizes are main file lengths before preparation and after verification, not bytes written.

The [accounting rules](../tests/incident_latency/accounting.blood) separate completions, timeouts (over 2 s from due), failed statuses and unresolved observations. Invalid timing, missing responses, wrong content, missing command spans or unmatched writes cannot be successes. Drain late responses for reconciliation, **not** for credit. `pending_at_end` counts offers unfinished at the planned cutoff; it is not the final unresolved count. Throughput is completions divided by the longer of the planned interval and time to drain (`rate_milli_per_s` is thousandths of an operation per second).

For p50, p95 and p99, sort completed times and select rank `ceil(percent × offered / 100)`. If that rank exceeds completions there is no finite value. Dispatch and handler-arrival diagnostics use observed timestamps even on late calls. Do not subtract percentiles to estimate waiting time.

After each run, [reopen the verified store](../tests/incident_latency/reconcile.blood). A `303` is not a receipt. Match the original action key and input fingerprint to its receipt, then the returned entry ID, incident, company, author, visibility and exact marker to the stored record and requester-visible history. Check the paginated pages for both requesters, including warm-up replies. Extra, repeated or hidden entries, another company's data, a changed snapshot or incomplete measurements invalidate the run.

The [native controls and finite model](verification/workspace.md#guide-a-request-through-the-workspace) check refusal, unchanged state, lost responses and accounting. They do not prove latency. These short, warm runs exclude browser rendering, TLS, WAN, workers, other store engines and sustained production traffic. [Data growth](https://github.com/martinthommesen/Bloody-OpenMSP/issues/627) and [large stored workloads](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654) need separate measurements.

# What does one incident cost as company data grows?

This [local comparison](https://github.com/martinthommesen/Bloody-OpenMSP/issues/627) varies stored data at fixed foreground concurrency. One requester opens the queue, reads the same ticket and posts one public reply. Then a worker delivers one pending event. Each journey starts from a fresh copy of an encrypted v25 store. No customer files, configured installation, network service or live peer are needed.

It uses the queue, detail and comment routes from the [loopback workload](../incident-latency.md), but holds the requester’s visible data fixed and adds a worker. On this build, the loopback operators also read a sign-in directory on queue and reply; this requester does not. Do not compare the active-time rates here with the arrival rates there.

[See the three Linux runs](incident-growth-results.md) for the first measured slowdown, stage costs, sizing recommendation, historical v24 comparison and unavailable PostgreSQL operations.

## Reproduce the comparison

Run from a trusted checkout after [setup](../development.md). Start with the small native checks. Only the second command requests the optimized trial.

```sh
BLOOD_THREADS=4 BLOOD_NO_VERDICT_CACHE=1 blood test tests/incident_growth tests/state/incident_growth.blood --engine native --show-output --timeout 150
BLOOD_THREADS=4 BLOOD_NO_VERDICT_CACHE=1 OPENMSP_TEST_INCIDENT_GROWTH=bounded-95x24 \
  blood test tests/incident_growth/trial.blood --engine native --release --timeout 900 --show-output
```

Require a passing test, eight `GROWTH_PLAN` lines, 32 `GROWTH_COST` rows with 102 completions each and the final `GROWTH_COMPLETE` line. The ungated test returns without measuring. Never use a partial run: a missing sample, timeout, refusal, wrong page, unexpected effect, absent probe or nonadvancing clock invalidates the comparison. The test timeout is a safety stop, not an application deadline.

The [trial](../../tests/incident_growth/trial.blood) runs three rounds in one process. Each round starts with one checked but excluded journey per fixture, then 34 measured journeys per fixture. Rotate the first fixture by one each pass and each round. Within a journey, only the selected operation runs in the foreground. No cache flush: each file has just been copied and the requester has signed in. The limit is seven source images of at most 32 MiB each, one disposable copy at a time and 3,264 measured operation samples. Output contains counts and aggregates, not pages, records or keys.

For each operation compare every size with baseline and busy with idle. Report the first tested increment with at least twice the control p95 and at least 5 ms extra in **each** matched round as a material slowdown. To replicate the report, run the optimized command three times in separate processes, one at a time. Check all nine rounds; do not average percentiles. Compare each invocation’s 102-sample page and reply p95 separately to the proposed 200 ms target from [#554](https://github.com/martinthommesen/Bloody-OpenMSP/issues/554); a slow completion is not a timeout. A crossing is a reason to investigate, not a supported deployment boundary.

Label each raw output and normalize the three runs into the published TSV. Then validate the rows, their arithmetic and the matched slowdown matrix. The reporter rejects missing or duplicate rows, wrong fixture plans, incomplete samples, inconsistent retries or phases and quiet-case retries. The tests include synthetic arithmetic controls and the published evidence.

```sh
python3 -I evidence/incident-growth/report.py --labeled A=run-A.log --labeled B=run-B.log \
  --labeled C=run-C.log > runs.tsv
python3 -I evidence/incident-growth/report.py --check-tsv evidence/incident-growth/runs.tsv --slowdown
python3 -I evidence/incident-growth/test_report.py
```

The tests check the current `runs.tsv` and the preserved 1 January `runs-20270101.tsv` against their published aggregates and slowdown matrices.

## What stays fixed

The [fixture](../../tests/incident_growth/fixture.blood) starts at Unix second `1800000000`. Acme has 24 other requester tickets, a TMF621 subscription, then priority-2 `INC-25`. West has one ticket. Both have one site. The business clock advances one second per reading round, then stays at `1800000024`. Seed `627554` resets the synthetic session and form draws on each journey. The host still supplies store encryption and query hash randomness. Each growth command goes through domain execution, then the fixture saves each company once, reopens it to check counts and inspects the store. **Preparation is not application timing.**

| Fixture | Increment over baseline |
| --- | --- |
| Baseline | None |
| Selected24 / Selected48 / Selected95 | Acme adds 24 / 48 / 95 monitors and the same number each of resources and service deliveries. Each monitor has 24 good readings: 576 / 1,152 / 2,280 in all. |
| Idle / Busy | West instead gets the 95/95/95/2,280 increment. Both use the **same source image**. Only Busy adds traffic. |
| History | 95 internal notes on `INC-25` |
| Attachments | 95 internal 35-byte text attachments. To respect the 32-file limit, `INC-25`, `INC-24` and `INC-23` receive 32, 32 and 31. No file fetch. |

The [journey](../../tests/incident_growth/workload.blood) checks full requester HTML body digests against baseline, one link with the expected title and display key for each of the 25 tickets, target title and display key, hidden data and the reply form. It submits the rendered action key and requires the same redirect. A fresh open must replay the exact stored reply, with one visible entry, expected author, company, ticket, text and time. A public reply **does not** create a delivery. The worker claims the original creation event, sends its exact payload and key to an offline receiver and records one HTTP 202 completion. Inspection must find one more receipt and three more journal entries (reply, claim, completion), plus one of each per West write. Replaying the key must not change the inspected snapshot.

In Busy an independent West writer takes the actual transaction before each foreground operation and waits at the post-admission wall-clock read. The foreground timer starts and releases it. Join and verify the overlapping append after the operation, then reconcile all four West IDs and bodies. This deliberately puts one arrival behind a writer, not behind a sustained burst. The later calls see earlier West appends, not an ever-growing stream across journeys.

## Read a row

Each row gives the case, operation, starting file bytes and JSON. `latency_ns` and worker `dispatch_ns` are nearest-rank p50/p95/p99, using rank `ceil(n × p / 100)` on unsummarized samples. `round_p95_ns` keeps the three repeats separate. `over_target` counts elapsed times over 200 ms. Divide `milliops_per_second` by 1,000 for completions per second of **active operation time** (count / summed intervals). It is not offered load, saturation or whole-run throughput. The footer clock includes warmups, copies, sign-in, synchronization, reconciliation and teardown, but not source generation.

`totals` sums foreground samples. Divide by `completed` for arithmetic means; do not add percentiles. [Test-only probes](../../tests/incident_growth/meter.blood) wrap the host clock, randomness and filesystem around real [transactions](../../adapters/database/transactions.blood). The intervals follow this pinned implementation, not a generic SQLite profiler:

| Counter | Boundary and interpretation |
| --- | --- |
| `elapsed`, `dispatch_ns` | Monotonic nanoseconds around a complete in-process HTTP request and response or `run_cycle`; dispatch is cycle start to receiver entry, including claim, not event age or network time. |
| `opens`, `file_opens`, `retries`, `retry_ns` | Store acquisition attempts and successful main-file descriptor opens are separate. A writer can also open the header to check the journal mode. The 16-byte query-key draw starts an acquisition. Each [busy backoff](../../adapters/database/open.blood) ends a failed attempt and starts another; retry time includes that failed attempt and sleep. It is charged to the operation, not another completion. |
| `reader_ns`, `writer_ns`, `admit_ns` | Successful reader open through snapshot pin. Successful writer open, including the full bsqlite admission walk, up to the first main-file exclusive range lock request. Then the exclusive request through `BEGIN IMMEDIATE` and the transaction wall-clock read. These are Linux rollback-file boundaries; the last interval is not pure lock wait. |
| `load_ns` | From the post-acquisition clock through [loading](../../adapters/database/partitions.blood) the provider directory and selected company, including decryption, decoding and validation. For ordinary commands the next boundary is the 44-byte transaction draw. For the [ticket snapshot](../../adapters/database/ticket_snapshot.blood) it is file close, which includes the read commit, initial authorization and zone setup. |
| `command_ns` | For ordinary commands, from the transaction draw to the first seal draw or a read's last close: authorization, record selection, domain work, any receipt lookup and read transaction finish. For detail, from snapshot close to response completion: in-memory authorization, section queries and rendering together. These probes cannot isolate a pure selector. |
| `commit_ns` | First seal draw through final close, including receipt or journal page seals, company re-encryption and SQLite commit. Remaining elapsed time includes HTTP, rendering, worker logic and other work outside these boundaries. |
| `open_bytes`, `load_bytes`, `read_bytes`, `written_bytes` | Successful positioned file I/O: bytes read during acquisition (including retries), during load, across the entire operation and bytes written across the operation. The wrapper routes positioned writes through Blood's counted file interface instead of the native descriptor shortcut. These counts include repeated transfers and rollback-journal traffic, not unique data or physical device I/O. |
| `heap` | Foreground thread's cumulative allocated-byte delta, not retained memory, peak RSS or allocations by a separate writer. |

The timing includes probe overhead. It excludes sockets, browser rendering, external dependencies, queueing before the timer, cold-start behavior, other threads' resource cost and OS cache misses as a separate metric. There is no client timeout measurement. Completed transaction spans must independently agree with acquisition attempts minus retries: 2/1/2/2 for queue/detail/reply/worker, including one writer for the reply and two for the worker. A page must open the main file once per acquisition attempt. Recheck these boundaries on a different toolchain, adapter or route.

## What the checks establish

The [identity checks](../../tests/incident_growth/identity.blood) reject a substituted ticket even if the same page appears in every run and still contains 25 rows. The document check consumes each expected company, key and title once. The HTML check pairs the title and display key with its destination. These checks run outside the timed request. Earlier [measurements](incident-growth-results.md) used the original count and whole-page digest checks.

The [finite model](../../tests/state/incident_growth.blood) requires exhaustive `Proved`: 18 states and 162 edges. Six selected-company cases (base, one to three monitor/resource/service triples with two readings each, one private note or one private file) cross exact retry, changed body and foreign scope. Each checks the queue, private projections, journal, single keyed reply and unchanged partition after replay or refusal. It excludes real storage, large sizes, neighbor traffic, worker scheduling, arbitrary faults and timing. [Native smoke tests](../../tests/incident_growth/smoke.blood) separately check refusal with unchanged encrypted bytes and inspection, overlapping writes, reconciliation and invalid measurements. An offline control also checks the baseline image and requester against the [PostgreSQL drill’s](record-incident.md) source and role restrictions, and checks that queue, detail, requester reply and delivery operations remain outside the qualified PostgreSQL scope. It does not connect to PostgreSQL.

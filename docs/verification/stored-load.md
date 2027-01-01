# Compare tenant placement in a stored workload

This is a local command trial for [issue 654](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654), **not** a supported tenant count or a PostgreSQL result. Use the [HTTP exercise](../incident-latency.md) for queue and detail pages. The trials have different start points and different work per offer.

**At the higher rate, adding workers hid a write delay in the aggregate.** In the second eight-worker concentrated burst, p95 was 91.17 ms overall but 420.58 ms for public replies. The quiet company and provider both finished all ten reads. For this mix, start with the lower 50 offers/s pilot and watch replies separately. Do not infer that more workers raise the write ceiling.

## Observations on 1 January 2027

Linux 6.1.158+, Ubuntu 24.04, AMD EPYC x86-64, 4 vCPUs, 16,795,611,136 bytes RAM, no swap, one ext4 volume. Before the pilot `/tmp` had 56,208,039,936 bytes free. Blood 0.0.23 (`304e45c1`, store vintage `ce5d0f30`), native release, Clang 18.1.3, OpenSSL 3.5.10, [BSQLite 0.1.0](../../package.lock), `openmsp/v25/aes-256-gcm`. Measurement sources: [d3d49115](https://github.com/martinthommesen/Bloody-OpenMSP/commit/d3d49115345f4af1ac9e0ffd3c85b41388bcc806) plus the test-only [incident repair](https://github.com/martinthommesen/Bloody-OpenMSP/pull/726) at `9e009c79` and these workload tests (tree `9a43eb6a13579d1d333dabb201024d0443c8bdae` before documentation and evidence). No toolchain, storage or scheduler changes. No competing build was started during the recorded matrix.

The [per-operation observations](../../evidence/stored-load/offers.tsv) join the [tenant and command summaries](../../evidence/stored-load/runs.jsonl) on `mode` and `run`. All times below are milliseconds rounded from those nanoseconds. “Hot” means concentrated. The last column counts offers still outstanding at the end of the scheduled interval.

| Mode and leg | Workers | Placement | All p50 / p95 / p99 | p95 reply / quiet / provider | Pending |
| --- | ---: | --- | ---: | ---: | ---: |
| pilot 1 | 1 | spread | 52.36 / 67.16 / 78.17 | 41.84 / 78.17 / 78.60 | 0 |
| pilot 2 | 1 | hot | 53.19 / 63.13 / 66.09 | 40.51 / 66.09 / 66.55 | 0 |
| pilot 3 | 8 | spread | 8.29 / 58.58 / 62.78 | 62.78 / 7.11 / 6.69 | 0 |
| pilot 4 | 8 | hot | 7.35 / 57.62 / 59.32 | 59.32 / 6.44 / 5.60 | 0 |
| pilot 5 | 8 | spread | 6.67 / 57.59 / 59.48 | 59.48 / 6.67 / 5.46 | 0 |
| pilot 6 | 8 | hot | 6.32 / 54.80 / 59.81 | 59.81 / 7.01 / 5.88 | 0 |
| pilot 7 | 1 | spread | 54.91 / 64.50 / 66.46 | 43.63 / 66.46 / 67.10 | 0 |
| pilot 8 | 1 | hot | 50.20 / 64.26 / 65.34 | 41.56 / 65.34 / 65.78 | 0 |
| small 1 | 1 | one | 44.07 / 167.64 / 167.64 | 167.64 / — / — | 0 |
| pressure 1 | 1 | spread | 32.00 / 42.06 / 42.62 | 27.59 / 42.62 / 42.99 | 0 |
| pressure 2 | 1 | hot | 28.26 / 36.96 / 39.75 | 24.15 / 39.75 / 40.01 | 0 |
| pressure 3 | 8 | spread | 6.26 / 47.81 / 145.18 | 145.18 / 16.49 / 15.76 | 1 |
| pressure 4 | 8 | hot | 6.40 / 49.57 / 145.96 | 145.96 / 15.75 / 15.57 | 1 |
| pressure 5 | 8 | spread | 5.71 / 48.37 / 59.42 | 59.42 / 19.89 / 18.02 | 2 |
| pressure 6 | 8 | hot | 8.80 / 91.17 / 420.58 | 420.58 / 22.92 / 20.60 | 5 |
| pressure 7 | 1 | spread | 34.78 / 52.76 / 60.68 | 36.48 / 60.68 / 61.03 | 0 |
| pressure 8 | 1 | hot | 29.23 / 45.98 / 49.52 | 29.88 / 49.52 / 50.05 | 0 |

**1,610 offered, 1,610 accepted, 1,601 by cutoff, nine verified later.** The 322 replies included all nine. No refusal, wrong answer, unknown admission, two-second timeout, unresolved outcome or missing entry remained. Seventeen extra commands were exact replays. Each spread leg completed 20/20 for each of firms 0–3, each hot leg 80/80 for firm 0 and 0/0 for firms 1–3. In both placements firm 4 and the provider completed 10/10 each by cutoff.

The late IDs were pressure leg 3: firm 1, ID 50; leg 4: firm 0, ID 70; leg 5: firms 0 and 2, IDs 80 and 91 respectively; leg 6: firm 0, IDs 40, 70, 71, 90 and 91. Six requests exceeded 200 ms, not the same set as those nine. Leg 6 took 899,026,023 ns including drain, not 500 ms. Its slowest reply (70) took 549,026,023 ns from due, including 508,000,000 ns of requested backoff. Both reads and writes can wait for [store admission](../../adapters/database/open.blood); 3,728 of 4,052 ms of requested waits under pressure came from replies. This is evidence of contention, not proof of starvation or a disk bottleneck.

| Invocation | Seed bytes / journal entries / receipts | Final bytes per live, backup **or** restored file | Peak RSS bytes | Command CPU ns | Positional read bytes / thread write bytes | Extra calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| pilot | 2,408,448 / 1,625 / 15 | 2,457,600–2,465,792 | 87,072,768 | 4,246,262,124 | 1,439,722,008 / 157,361,080 | 8 |
| small | 14,204,928 / 9,692 / 90 | 14,213,120 | 142,647,296 | 596,314,782 | 169,000,236 / 34,739,666 | 1 |
| pressure | 2,408,448 / 1,625 / 15 | 2,457,600–2,465,792 | 86,736,896 | 3,089,406,927 | 1,467,385,076 / 156,975,272 | 8 |

Installation took 150,534,507 / 7,157,664,129 / 170,576,173 ns respectively. The restored copy and verification took 76,428,157–111,002,173 ns across the two crossovers and 492,397,620 ns for Small. These are warm local copies, not recovery objectives. Small's two replies produced 34,739,666 bytes of thread writes for 8,192 bytes of net file growth. Do not size the write workload from net growth. Linux scheduler ticks can span short calls; a measured zero delta does not mean no CPU work. No operator time, infrastructure or backup tariff was available. Cost per success is **unpriced**, with denominators 800, 10 and 800 respectively.

### Keep the comparisons separate

- The [earlier pilot](https://github.com/martinthommesen/Bloody-OpenMSP/blob/659dff4f1f6d4e90e32bf64d2c8e55d8102d4919/docs/verification/workload-pilot.md) describes a development build, one-company smoke with 500 inventory records, 50 historical tickets, three swarm tickets and five monitors. The reported three on-time offers out of five leave two outside that count, not necessarily rejected or lost. No per-ID evidence here resolves them. Neither the old in-memory surveys nor this differently shaped release trial fills that gap.
- Repeated the [incident control](../incident-latency.md) at 50 ms on the repaired base, before this matrix. All 800 HTTP offers over a quiet and busy pair reconciled, including 400 writes. With the host otherwise idle, busy p95 in ns was 83,488,423 queue, 77,090,132 detail, 92,230,943 reply and 89,526,828 neighboring reply. Seven results including five writes arrived after the five-second cutoff. A separate run overlapping compilation had 27 late results and missed the 200 ms target. Keep the original 60 + 40/s burst tied to its revision, not a sustained budget.
- [Issue 627](https://github.com/martinthommesen/Bloody-OpenMSP/issues/627) holds ticket content fixed while varying company growth. Here the working set, command mix and rates change between Small and the crossover. No HTTP page-selection, clock-count or indexed-open improvement can be inferred.
- Still untested here: live indexed record migration, realistic long histories and retention, approvals and balance changes, exports, telemetry ingestion, integrations, concurrent durable workers, enforced fairness and connection limits, process loss and independent recovery. No external connection, replica, paid service or operator acceptance was involved.

## Reproduce on Linux

Start with the [locked toolchain and packages](../development.md) on a disposable host. Do not supply any store, endpoint or credentials. Run from the repository root. The [trial](../../tests/stored_load/trial.blood) creates new private temporary directories. The default test suite skips the timing loop unless you explicitly select it.

```bash
set -eu
umask 077
export BLOOD_NO_VERDICT_CACHE=1
unset OPENMSP_TEST_STORED_LOAD OPENMSP_TEST_LOAD_COST_MINOR
blood test tests/stored_load tests/state/stored_load.blood --engine native --show-output
export BLOOD_THREADS=12
logs=$(mktemp -d)
printf 'Results: %s\n' "$logs"
for mode in pilot small pressure; do
  OPENMSP_TEST_STORED_LOAD=$mode \
    blood test tests/stored_load/trial.blood -k 'trial: stored tenant' \
      --engine native --release --show-output --timeout 600 >"$logs/$mode.log" 2>&1
  grep -E '^STORED_(SEED|RUN|TOTAL)=' "$logs/$mode.log"
done
```

Stop on a nonzero exit, unverified copy, missing output or cached test. Require one executed test per log. The [headroom check](../../tests/stored_load/meter.blood) requires `/usr/bin/df` and `/proc/meminfo`, at least 4 GiB available on the temporary volume and 4 GiB available RAM before installation and each crossover leg. It cannot see a tighter container quota or reserve resources. Check your own limits, other writers and [compiler cache space](../development.md#manage-the-build-cache) separately. Do not run the two modes concurrently.

## What goes on disk

The [site fixture](../../tests/stored_load/fixture.blood) fixes seed 42 in the synthetic identifiers and link rotation. Each site buys and receives 20 individually numbered assets against a reviewed NOK 2,400 invoice. One assertion batch records 64 resources, 12 resource-facing services, four customer-facing services and their directed dependencies. A company also has one incident with a separate requester. IDs assigned by the application, sealing randomness and wall clocks are fresh. These are not the 90-day, telemetry or complete mixed histories of the earlier design.

| Fixture | Companies × sites | Assets | CIs | Links | Scope |
| --- | ---: | ---: | ---: | ---: | --- |
| Reduced pilot | 5 × 1 | 100 | 400 | 1,000 | Stored, one site per company; no cross-site links |
| Small | 1 × 30 | 600 | 2,400 | 6,000 | Stored, serial command sample and restore |
| Medium | 30 × 100 | 60,000 | 240,000 | 900,000 | Site inputs only |
| Reference | 300 × 300 | 1,800,000 | 7,200,000 | 27,000,000 | Site inputs only |
| Stress | 1,000 × 500 | 10,000,000 | 40,000,000 | 300,000,000 | Site inputs only |

Outside the pilot, every tenth dependency crosses to the next site in the same five-site region. The coordinate checks exercise the last site of the last company in each tier and reject out-of-range inputs. They do not install those tiers. Medium and larger stores are disabled, even with free disk. The [v25 partition](../../adapters/database/partitions.blood) opens the company's current data and directory; indexes on stored owners and pages are not per-asset or graph indexes. [BSQLite's buffered row limit](record-capacity.md#which-fixtures-qualify) applies independently of free disk. The [indexed transaction work](https://github.com/martinthommesen/Bloody-OpenMSP/issues/646) does not yet qualify this mix.

**Even the reduced pilot exceeds the separate business selection.** A private native comparison against the `business-qualification/1` candidate (tree `3145d472d899bd13248e1a76d53eb23388020a2a`) selected 64 standalone node assertions and refused the 65th. The bound is 64 current company dependencies **combined**, not 64 nodes plus unrelated assets and links. All five reopened pilot partitions have 20 assets and 280 assertions apiece, before counting the site and ticket. Each failed selection with 409 and preserved the source bytes. The owner admission check also refused a 280-assertion request with 400; its limit is eight. `business-16` and `business-64` vary unrelated teams, not graph capacity. This checks selection and admission before SQL, not a PostgreSQL load test. Splitting batches alone would not overcome the combined bound.

Before provisioning, measure sealed live records and relationships, index and membership bytes, retained journal history, transient logs, replica count, closed backup, parallel restore and migration workspace separately on the intended adapter. Check peak usage including overlapping copies, retention during recovery and reserve. The issue's approximately 1.23 and 11.45 TiB working-space estimates are **not observations**. Neither dedicated capacity nor funding is authorized. Keep Stress unchanged until stored evidence warrants another choice.

## Measurement contract

For the pilot, compare the same 100 scheduled IDs in each of eight fresh copies of one verified seed. Use one, eight, eight and one simultaneous command workers, running distributed then concentrated at each setting. These are in-process Blood tasks, not additional servers or queue workers. Warm with one serial search per company plus lanes 2–9 of the first distributed round. Keep the OS cache warm. There is no HTTP, TLS, network or external side effect.

Offer ten commands together every 200 ms for two seconds. [Lanes 0–7](../../tests/stored_load/commands.blood) are two public replies, serial search, one-hop graph, service impact, assertion history, purchase read and ticket detail. Distribute those 80 offers evenly across firms 0–3 or concentrate all 80 on firm 0. Keep firm 4's quiet ticket read and the provider owner's directory list in each round. Keep the original due time even if dispatch falls behind. The first write discards a successful acknowledgement and repeats the exact command with its original key. This is a controlled replay, not a process interruption. After verifying the pilot, `pressure` repeats its crossover on a new seed store at 50 ms between rounds (200 offers/s over 500 ms). Compare placements within one invocation, not across seed stores.

Small uses one serial worker with the same public reply, serial search, history, purchase and detail operations (lanes 0, 2, 5, 6, 7), offered once each over one second, then repeated. Warm up with the company's search and those four reads. Expect one run with ten samples. This is a larger inventory with a different load, not the placement control.

**Target set before running:** each operation and active tenant should meet 200 ms p95 from scheduled time; no incorrect answers, duplicates, hidden writes, unresolved outcomes or losses. Rank p50, p95 and p99 using `ceil(percent × offered / 100)` among verified durations within two seconds. A missing rank is not zero. The two-second deadline marks a timeout, not cancellation. A result after the run cutoff may still meet its individual deadline. Throughput uses the longer of the planned interval and actual drain time.

Read `STORED_RUN` followed by exactly 100 `STORED_SAMPLE` lines per pilot leg. Identify outcomes by (run, ID), never by attempt or completion order. `*` is the provider. Compare operation groups and tenant groups separately; each set sums to `all`. Idle firms remain visible with zero offers. Check:

- `offered = accepted + refused + unknown_admission`. A successful command reply establishes admission. A confirmed refusal does not. An ambiguous error cannot be inferred from a timeout.
- `accepted = by_cutoff + after_cutoff + failed + unresolved`. Only verified distinct results count as successes. Check timeouts separately. `pending_at_cutoff` includes any unfinished call. Retries add work and latency, never credit.
- [Restore and reopen](../../tests/stored_load/reconcile.blood) the closed copy. Match the scoped key, input fingerprint, saved result, timeline ID and text, author, audience, incident and requester history. Recount purchased serials and topology endpoints. Unexpected effects, missing evidence or changed checkpoints invalidate the run. This same-build closed copy is not a migration or failover rehearsal.
- Meter command-thread CPU via Linux scheduler runtime, cumulative per-thread heap allocation, positional file reads (`read_at`), Linux thread `wchar` deltas, requested command sleeps and whole-process peak RSS. `wchar` includes writes to all descriptors, not just the database; BSQLite's non-append pager writes bypass the ordinary `write_at` hook. Neither counter measures device traffic or SQL queries. Elapsed time includes dispatch lag and command returns, not verification, fixture setup or restore. No independent scheduler guarantee, admission quotas, network connection limits or sustained throughput follow from these samples.

For one invocation, add actual allocated host, storage, I/O, backup/restore, administration and other costs in one currency. If known, supply their sum in integer minor units as `OPENMSP_TEST_LOAD_COST_MINOR` for that invocation only. `STORED_TOTAL` gives the exact ratio to successes across its legs, including verified late completions. Leave unknown cost unset (`unpriced`); no successes gives an undefined denominator even for zero spend. Include replay costs in the numerator, not an extra result.

Separate native controls attempt another company's write (403) and hold a real competing writer across a zero-budget attempt (503 `store_busy`). Both must preserve the verified snapshot. After releasing the writer, the original command and retry must produce a single visible entry. The [accounting controls](../../tests/stored_load/outcomes.blood) also exercise 100 synthetic observations: five refused, 92 completed by cutoff, one later success with two retries, one failure and one unresolved. The [finite model](../../tests/state/stored_load.blood) requires `Proved` over 30 states and 270 generated edges: five outcomes × three finish times × retry present or absent, with duplicate-ID refusal. It does not model concurrency, storage, the clock or the application.

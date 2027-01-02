# Compare tenant placement in a stored workload

This is a local command trial for [issue 654](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654), **not** a supported tenant count or a PostgreSQL result. Use the [HTTP exercise](../incident-latency.md) for queue and detail pages. The trials have different start points and different work per offer. Use the [scale preparation guide](stored-scale.md) for bounded fixtures through Stress, the sizing worksheet and what remains unauthorized or unrun.

**At 200 offers/s, public replies missed the 200 ms p95 target in all four eight-worker bursts.** In the first concentrated burst, p95 was 56.85 ms overall but 417.90 ms for replies. The quiet company and provider both finished all ten reads by cutoff in every leg. For this mix, start with the lower 50 offers/s pilot and watch replies separately. Do not infer that more workers raise the write ceiling.

## Observations on 1 January 2027

Linux 6.1.158+, Ubuntu 24.04, AMD EPYC x86-64, 4 vCPUs, 16,795,611,136 bytes RAM, no swap, one ext4 volume. Before the pilot `/tmp` had 44,762,800,128 bytes free. Blood 0.0.23 (`304e45c1`, store vintage `ce5d0f30`), native release, Clang 18.1.3, OpenSSL 3.5.10, [BSQLite 0.1.0](../../package.lock), `openmsp/v25/aes-256-gcm`. Measurement sources: [108afc78](https://github.com/martinthommesen/Bloody-OpenMSP/commit/108afc782525ad10eba2a816315c0c0a221b82e2) (tree `7f829a4a6a34a0b166153adbcffb299753ece13a`). No toolchain, storage or scheduler changes. No competing build was started during the recorded matrix.

The [per-operation observations](../../evidence/stored-load/offers.tsv) join the [tenant and command summaries](../../evidence/stored-load/runs.jsonl) on `mode` and `run`. All times below are milliseconds rounded from those nanoseconds. "Hot" means concentrated. The last column counts offers still outstanding at the end of the scheduled interval.

| Mode and leg | Workers | Placement | All p50 / p95 / p99 | p95 reply / quiet / provider | Pending |
| --- | ---: | --- | ---: | ---: | ---: |
| pilot 1 | 1 | spread | 46.50 / 65.96 / 66.88 | 43.68 / 66.42 / 66.93 | 0 |
| pilot 2 | 1 | hot | 45.53 / 64.83 / 70.79 | 41.77 / 70.79 / 71.20 | 0 |
| pilot 3 | 8 | spread | 6.30 / 57.82 / 65.14 | 65.14 / 9.78 / 6.92 | 0 |
| pilot 4 | 8 | hot | 6.33 / 56.16 / 60.53 | 60.53 / 6.72 / 5.98 | 0 |
| pilot 5 | 8 | spread | 7.37 / 58.59 / 60.70 | 60.70 / 7.71 / 5.71 | 0 |
| pilot 6 | 8 | hot | 6.95 / 58.35 / 61.64 | 61.64 / 8.37 / 6.95 | 0 |
| pilot 7 | 1 | spread | 42.51 / 60.67 / 63.63 | 40.49 / 63.63 / 64.07 | 0 |
| pilot 8 | 1 | hot | 53.14 / 66.89 / 72.30 | 41.91 / 72.30 / 72.81 | 0 |
| small 1 | 1 | one | 55.58 / 156.58 / 156.58 | 156.58 / n/a / n/a | 0 |
| pressure 1 | 1 | spread | 29.93 / 66.43 / 70.28 | 47.61 / 70.28 / 70.54 | 0 |
| pressure 2 | 1 | hot | 28.91 / 38.57 / 45.15 | 25.25 / 45.15 / 45.42 | 0 |
| pressure 3 | 8 | spread | 27.44 / 288.02 / 538.72 | 538.72 / 46.14 / 46.58 | 7 |
| pressure 4 | 8 | hot | 11.68 / 56.85 / 417.90 | 417.90 / 20.14 / 19.20 | 4 |
| pressure 5 | 8 | spread | 17.24 / 164.94 / 405.64 | 405.64 / 74.12 / 25.91 | 6 |
| pressure 6 | 8 | hot | 12.07 / 154.45 / 289.38 | 289.38 / 30.20 / 30.84 | 6 |
| pressure 7 | 1 | spread | 32.22 / 71.47 / 74.88 | 51.20 / 74.49 / 74.94 | 0 |
| pressure 8 | 1 | hot | 32.57 / 65.37 / 68.57 | 48.49 / 68.57 / 69.00 | 0 |

**1,610 offered, 1,610 accepted, 1,587 by cutoff, 23 verified later.** Of 322 replies, 22 finished late. The other late result was an asset search. No refusal, wrong answer, unknown admission, two-second timeout, unresolved outcome or missing entry remained. Seventeen extra commands were exact replays. After drain each spread leg completed 20/20 for each of firms 0 to 3, each hot leg 80/80 for firm 0 and 0/0 for firms 1 to 3. In both placements firm 4 and the provider completed 10/10 each by cutoff.

Only pressure legs 3 to 6 had late results. In leg 3 the late IDs were 10, 31, 50, 60, 61, 62 (search) and 71. That leg took 838,719,197 ns including drain, not 500 ms. Its slowest reply (10) took 544,824,899 ns from due, including 508,000,000 ns of requested backoff. Across all legs, 20 offers took more than 200 ms; 17 of those also finished after cutoff. Both reads and writes can wait for [store admission](../../adapters/database/open.blood); 8,460 of 9,756 ms of requested waits under pressure came from replies. This is evidence of contention, not proof of starvation or a disk bottleneck.

Small accepted and completed ten offers in its two-second window (5 offers/s). The first was due at `start` = 385,312,303,134 ns and the last at `start + 1,800,000,000` ns. The recorded `cutoff` was 387,312,303,134 ns. The extra attempt on ID 0 did not add an offer.

| Invocation | Seed bytes / journal entries / receipts | Final bytes per live, backup **or** restored file | Peak RSS bytes | Command CPU ns | Positional read bytes / thread write bytes | Extra calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| pilot | 2,408,448 / 1,625 / 15 | 2,457,600 to 2,465,792 | 86,548,480 | 4,093,219,983 | 1,436,002,540 / 157,147,704 | 8 |
| small | 14,204,928 / 9,692 / 90 | 14,213,120 | 142,405,632 | 630,352,920 | 169,000,236 / 34,739,666 | 1 |
| pressure | 2,408,448 / 1,625 / 15 | 2,457,600 to 2,465,792 | 86,540,288 | 3,613,114,250 | 1,515,272,576 / 156,819,368 | 8 |

Installation took 212,382,183 / 7,138,272,020 / 221,581,622 ns respectively. The restored copy and verification took 75,710,493 to 115,779,979 ns across the two crossovers and 540,314,054 ns for Small. These are warm local copies, not recovery objectives. Small's two replies produced 34,739,666 bytes of thread writes for 8,192 bytes of net file growth. Do not size the write workload from net growth. Linux scheduler ticks can span short calls; a measured zero delta does not mean no CPU work. No operator time, infrastructure or backup tariff was available. Cost per success is **unpriced**, with denominators 800, 10 and 800 respectively.

### Keep the comparisons separate

- The [first matrix](https://github.com/martinthommesen/Bloody-OpenMSP/blob/44922b2fc3b22a19895c65aa4f7a22bbcf6955d4/docs/verification/stored-load.md) counted nine late results and checked only for the direct service among same-site rows. The results above replace it with a fresh run checking the exact service set. Do not pool the samples or attribute timing differences to the validator.
- The [earlier pilot](https://github.com/martinthommesen/Bloody-OpenMSP/blob/659dff4f1f6d4e90e32bf64d2c8e55d8102d4919/docs/verification/workload-pilot.md) describes a development build, one-company smoke with 500 inventory records, 50 historical tickets, three swarm tickets and five monitors. The reported three on-time offers out of five leave two outside that count, not necessarily rejected or lost. No per-ID evidence here resolves them. Neither the old in-memory surveys nor this differently shaped release trial fills that gap.
- Repeated the [incident control](../incident-latency.md) at 50 ms on the repaired base, before this matrix. All 800 HTTP offers over a quiet and busy pair reconciled, including 400 writes. With the host otherwise idle, busy p95 in ns was 83,488,423 queue, 77,090,132 detail, 92,230,943 reply and 89,526,828 neighboring reply. Seven results including five writes arrived after the five-second cutoff. A separate run overlapping compilation had 27 late results and missed the 200 ms target. Keep the original 60 + 40/s burst tied to its revision, not a sustained budget.
- [Issue 627](https://github.com/martinthommesen/Bloody-OpenMSP/issues/627) holds ticket content fixed while varying company growth. Here the working set, command mix and rates change between Small and the crossover. No HTTP page-selection, clock-count or indexed-open improvement can be inferred.
- The [mixed-domain isolation exercise](stored-scale.md#mixed-domain-isolation-exercise) extends the five-company fixture functionally with a pending temporary-access approval, monitor and sample, alarm, hub subscription, generated usage statement, provider operations and a competing-writer alarm retry. It checks tenant reads and cross-tenant refusal; it is not a timing run.
- The [scale preparation guide](stored-scale.md) defines bounded fixtures through Stress, the sizing worksheet and the authorized-run procedure. No Medium, Reference or Stress store, dedicated-capacity run, live migration, long-history retention or operator acceptance has been executed. Still untested here: approval decisions and balance changes, live integration delivery, concurrent durable workers, enforced fairness and connection limits, process loss and independent recovery.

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

Stop on a nonzero exit, unverified copy, missing output or cached test. Require one executed test per log. The [headroom check](../../tests/stored_load/meter.blood) requires `/usr/bin/df` and `/proc/meminfo`, at least 4 GiB available on the temporary volume and 4 GiB available RAM before installation and each crossover leg. It cannot see a tighter container quota or reserve resources. Check your own limits, other writers and [compiler cache space](../development.md#manage-the-build-cache) separately. Run the three modes sequentially.

Recompute the published matrix and its accounting from the checked-in observations with Python 3:

```sh
python3 -I evidence/stored-load/test_reconcile.py
python3 -I evidence/stored-load/reconcile.py \
  evidence/stored-load/offers.tsv evidence/stored-load/runs.jsonl
```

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

For the pilot, compare the same 100 scheduled IDs in each of eight fresh copies of one verified seed. Use one, eight, eight and one simultaneous command workers, running distributed then concentrated at each setting. These are in-process Blood tasks, not additional servers or queue workers. Warm with one serial search per company plus lanes 2 to 9 of the first distributed round. Keep the OS cache warm. There is no HTTP, TLS, network or external side effect.

Offer ten commands together every 200 ms for two seconds. [Lanes 0 to 7](../../tests/stored_load/commands.blood) are two public replies, serial search, one-hop graph, service impact, assertion history, purchase read and ticket detail. Distribute those 80 offers evenly across firms 0 to 3 or concentrate all 80 on firm 0. Keep firm 4's quiet ticket read and the provider owner's directory list in each round. Keep the original due time even if dispatch falls behind. The first write discards a successful acknowledgement and repeats the exact command with its original key. This is a controlled replay, not a process interruption. After verifying the pilot, `pressure` repeats its crossover on a new seed store at 50 ms between rounds (200 offers/s over 500 ms). Compare placements within one invocation, not across seed stores.

All 160 pilot and pressure impact samples must report exactly four fresh customer-facing services in the requested company and site. The [six-hop reverse walk](../../domains/topology/commands.blood) from node 50 reaches service 76 in one hop and services 77, 78 and 79 in three hops each. Order does not matter. A duplicate, omission, extra row, wrong tenant, wrong distance or stale path fails the check.

Small uses one serial worker for **ten offers over two seconds (5 offers/s)**. Warm up with the company's search and four reads. Schedule a public reply, serial search, history, purchase and detail in that order, then repeat the sequence one second later. This is a larger inventory with a different load, not the placement control.

To check the replay, expect one `STORED_RUN` and ten `STORED_SAMPLE` rows in `small.log`. In schedule order the IDs are `0, 2, 5, 6, 7, 10, 12, 15, 16, 17`. For zero-based row **position** `i`, not ID, require `due - start = i × 200,000,000` ns (0 through 1,800 ms) and `cutoff - start = 2,000,000,000` ns. The retry on ID 0 shares its due time.

**Target set before running:** each operation and active tenant should meet 200 ms p95 from scheduled time; no incorrect answers, duplicates, hidden writes, unresolved outcomes or losses. Rank p50, p95 and p99 using `ceil(percent × offered / 100)` among verified durations within two seconds. A missing rank is not zero. The two-second deadline marks a timeout, not cancellation. A result after the run cutoff may still meet its individual deadline. Throughput uses the longer of the planned interval and actual drain time.

Read `STORED_RUN` followed by exactly 100 `STORED_SAMPLE` lines per pilot or pressure leg. Identify outcomes by (mode, run, ID), never by attempt or completion order. `*` is the provider. Compare operation groups and tenant groups separately; each set sums to `all`. Idle firms remain visible with zero offers. Check:

- `offered = accepted + refused + unknown_admission`. A successful command reply establishes admission. A confirmed refusal does not. An ambiguous error cannot be inferred from a timeout.
- `accepted = by_cutoff + after_cutoff + failed + unresolved`. Only verified distinct results count as successes. Check timeouts separately. `pending_at_cutoff` includes any unfinished call. Retries add work and latency, never credit.
- [Restore and reopen](../../tests/stored_load/reconcile.blood) the closed copy. Match the scoped key, input fingerprint, saved result, timeline ID and text, author, audience, incident and requester history. Recount purchased serials and topology endpoints. Unexpected effects, missing evidence or changed checkpoints invalidate the run. This same-build closed copy is not a migration or failover rehearsal.
- Meter command-thread CPU via Linux scheduler runtime, cumulative per-thread heap allocation, positional file reads (`read_at`), Linux thread `wchar` deltas, requested command sleeps and whole-process peak RSS. `wchar` includes writes to all descriptors, including descriptors other than the database; BSQLite's non-append pager writes bypass the ordinary `write_at` hook. Neither counter measures device traffic or SQL queries. Elapsed time includes dispatch lag and command returns, not verification, fixture setup or restore. No independent scheduler guarantee, admission quotas, network connection limits or sustained throughput follow from these samples.

For one invocation, add actual allocated host, storage, I/O, backup/restore, administration and other costs in one currency. If known, supply their sum in integer minor units as `OPENMSP_TEST_LOAD_COST_MINOR` for that invocation only. `STORED_TOTAL` gives the exact ratio to successes across its legs, including verified late completions. Leave unknown cost unset (`unpriced`); no successes gives an undefined denominator even for zero spend. Include replay costs in the numerator, not an extra result.

Separate native controls attempt another company's write (403) and hold a real competing writer across a zero-budget attempt (503 `store_busy`). Both must preserve the verified snapshot. After releasing the writer, the original command and retry must produce a single visible entry. The [accounting controls](../../tests/stored_load/outcomes.blood) also exercise 100 synthetic observations: five refused, 92 completed by cutoff, one later success with two retries, one failure and one unresolved. The [finite model](../../tests/state/stored_load.blood) requires `Proved` over 30 states and 270 generated edges: five outcomes × three finish times × retry present or absent, with duplicate-ID refusal. It does not model concurrency, storage, the clock or the application.

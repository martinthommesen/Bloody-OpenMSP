# Prepare and size stored scale workloads

This page records the repository-side deliverables for [issue 654](https://github.com/martinthommesen/Bloody-OpenMSP/issues/654): bounded fixtures through Stress, a mixed-domain isolation exercise, an explicit sizing worksheet and the procedure for an authorized stored run. The [measured Small, pilot and pressure matrix](stored-load.md) remains the only stored timing result. **No Reference or Stress store, dedicated-capacity run, migration or retention trial has been executed.**

## Fixture census and bounded generation

The [fixture generator](../../tests/stored_load/fixture.blood) defines one deterministic seed (`42`), URI scheme (`sid:42:<company>:<site>:<node>`), 20 assets and 80 configuration items per site, and the documented edge rotation. Every tenth edge crosses to the next site in a five-site region for Medium and above. A manifest records the fixture version, tier, seed, dimensions and link period.

| Fixture | Companies × sites | Sites | Assets | Configuration items | Links | Records (assets + CIs) | Stored qualification |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Reduced pilot | 5 × 1 | 5 | 100 | 400 | 1,000 | 500 | Stored v25, five companies |
| Small | 1 × 30 | 30 | 600 | 2,400 | 6,000 | 3,000 | Stored v25 |
| Medium | 30 × 100 | 3,000 | 60,000 | 240,000 | 900,000 | 300,000 | Bounded inputs only |
| Reference | 300 × 300 | 90,000 | 1,800,000 | 7,200,000 | 27,000,000 | 9,000,000 | Bounded inputs only |
| Stress | 1,000 × 500 | 500,000 | 10,000,000 | 40,000,000 | 300,000,000 | 50,000,000 | Bounded inputs only |

`load_batch` returns at most **10 sites** of generated inputs, so callers iterate bounded slices instead of holding an entire Reference or Stress tier in memory. The census and manifest tests exercise the first and last site of each tier without installing the tier. `load_fixture` still refuses Medium, Reference and Stress before creating a store. The pure `load_scale_capacity` gate distinguishes `Allowed`, `Unauthorized`, `InsufficientDisk`, `InsufficientMemory` and `StorageNotQualified`; it does not grant authorization.

```sh
blood test tests/stored_load tests/state/stored_load.blood --engine native --show-output
```

## Size live data, copies and working space

The [sizing worksheet](../../evidence/stored-load/sizing.py) reads the two published encrypted v25 seed sizes (pilot `2,408,448` bytes for 5 sites and Small `14,204,928` bytes for 30 sites) and decomposes them into a fixed `49,152`-byte base plus `471,859.2` bytes per 200-link site. It models 2,048 serialized bytes per inventory record, 256 per directed link and the measured `1.8432` expansion, then applies explicit, overridable factors for indexes, logs/retention, extra replicas, backup copies, temporary restore/migration copies and reserve. Small and pilot live bytes reproduce the measured seeds exactly; the larger tiers are modeled.

| Tier | Live GiB | Index GiB | Logs GiB | Replica GiB | Backup GiB | Temporary GiB | Reserve GiB | Working TiB | Prior modeled TiB | v25 company envelope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium | 1.450 | 0.725 | 2.900 | 1.450 | 1.450 | 2.900 | 2.175 | 0.013 | — | 49.55 MiB |
| Reference | 43.506 | 21.753 | 87.012 | 43.506 | 43.506 | 87.012 | 65.259 | 0.382 | 1.23 | 148.55 MiB |
| Stress | 307.617 | 153.809 | 615.234 | 307.617 | 307.617 | 615.234 | 461.425 | 2.704 | 11.45 | 315.05 MiB |

**The issue's approximately 1.23 TiB and 11.45 TiB are modeled authorization envelopes, not observations.** They are about 3.2× and 4.2× the measured-anchor baseline above because they include unmeasured histories, telemetry, indexes, replicas, backups and temporary copies beyond the default factors. Use the prior envelope for authorization discussions and replace every default with measured bytes before provisioning. No dedicated capacity or funding is authorized by this worksheet.

A v25 company partition is one encrypted text value capped at 64 MiB. Medium's modeled company envelope is close to that ceiling and is not qualified; Reference and Stress exceed it. Full stored scale runs therefore also depend on the indexed record storage work in [#646](https://github.com/martinthommesen/Bloody-OpenMSP/issues/646) and [#752](https://github.com/martinthommesen/Bloody-OpenMSP/pull/752), which is not selected by the shipped CLI, listener or workers.

```sh
python3 -I evidence/stored-load/sizing.py --format table
python3 -I evidence/stored-load/test_sizing.py
```

The checked-in [sizing report](../../evidence/stored-load/sizing.json) is the default worksheet output.

## Mixed-domain isolation exercise

The [mixed fixture](../../tests/stored_load/mixed.blood) extends the five-company stored fixture through production commands with a pending temporary-access approval, a monitor and sample, an alarm, a hub subscription and a generated usage statement. It checks tenant reads for telemetry history, approvals, finance status, bills, meter imports, alarms, subscriptions, deliveries, usage statements and exports, provider operations, and cross-tenant refusal. It also holds a real competing writer across an alarm ingestion and requires `503 store_busy`, an unchanged snapshot, and one replayable result after release.

The timed [pilot and pressure schedule](stored-load.md#measurement-contract) still covers its ten-lane mix: public replies, inventory search, one-hop graph, service impact, assertion history, purchase read, ticket detail, quiet tenant and provider directory. The mixed-domain test checks the additional domains functionally; it is not a timing run for them. Approvals that need a reviewer decision, balance changes, live integration delivery, concurrent durable workers, enforced fairness and connection limits remain outside both stored runs.

## Procedure for an authorized stored run

Before requesting capacity, freeze these inputs and publish them with the result:

- source revision and build flags (optimized/native release), Blood version, store format and adapter; operating system, CPU, RAM, swap, storage device, filesystem and free space;
- tier, seed, fixture manifest and whether the full population or a named prefix was installed; warm-up, cache state, run duration, offer rate, worker count and placement;
- explicit targets set before the first run: 200 ms p95 from scheduled time for interactive operations and per active tenant, no incorrect answer, duplicate, hidden write, unresolved outcome or loss, and an explicitly named deadline for every operation;
- isolation schedule: equal offered load distributed across tenants and concentrated on a few, with quiet tenants and provider workflows active; compare 1, 8, 8 and 1 simultaneous workers separately within supported limits;
- mixed demand: interactive reads and writes, approvals, finances, inventory search, relationship traversal, service impact, imports/exports, telemetry, history, integrations and concurrent jobs;
- failure and recovery cases: cross-tenant refusal, queue pressure, backpressure, connection limits, fair scheduling, process loss, independent restore and replay. Record what was actually exercised.

Report offered, accepted, refused and unknown admission; completed by cutoff, completed later, failed, unresolved and timed out; p50/p95/p99 from scheduled time using the offered denominator; retries separately as cost; CPU, memory, disk bytes, network, query counts, contention waits, amplification, backlog, per-tenant progress, recovery time and loss. Reconcile every accepted outcome by operation ID, including late results, and do not credit retries as extra successes. Include infrastructure, backup, administration and other run costs in one currency; divide by distinct successful outcomes and report `undefined: zero successes` when the denominator is zero.

The [reconciliation tool](../../evidence/stored-load/reconcile.py) recomputes every group and the accounting identities from raw observations. It reproduces the published 1,610 offered, 1,610 accepted, 1,587 by cutoff and 23 later outcomes across the 17 recorded legs, and rejects duplicates, altered summaries or mismatched groups.

```sh
python3 -I evidence/stored-load/reconcile.py \
  evidence/stored-load/offers.tsv evidence/stored-load/runs.jsonl
python3 -I evidence/stored-load/test_reconcile.py
```

## Reconcile prior work without pooling it

| Evidence | Build and shape | What it establishes | What it does not establish |
| --- | --- | --- | --- |
| [659dff4f pilot](https://github.com/martinthommesen/Bloody-OpenMSP/blob/659dff4f1f6d4e90e32bf64d2c8e55d8102d4919/docs/verification/workload-pilot.md) | Development build; smoke with 500 inventory records, 50 historical tickets, three swarm tickets and five monitors | A pilot and stopped-trial contract | Full stored runs; five-offer smoke reported three on time and leaves two outside that count, not necessarily rejected or lost |
| [Stored load matrix](stored-load.md) | Optimized native v25 on four vCPUs; five companies, Small and pressure | Distributed versus concentrated placement, 1/8/8/1 workers, restore and replay reconciliation | Reference/Stress capacity, PostgreSQL, fairness or connection limits |
| [#554 incident latency](../incident-latency.md) | Loopback HTTP with quiet and busy companies | Queue, detail and reply latency and the first limiting resource | Larger stored data or mixed-domain workload |
| [#627 incident growth](incident-growth.md) | Same ticket while company, neighbor, history and attachments grow | Where one incident's cost grows | Tenant placement or throughput |
| [#784 queue trial](queue-trial.md) | Offline paired exercise scorer | Correct cases per staff hour and safety stops for a future provider trial | Application timing or a provider result |
| [#800 order companies](https://github.com/martinthommesen/Bloody-OpenMSP/pull/800) | Private PostgreSQL trial at four company counts | One authorized order read's source work | Full stored workload, concurrent tenants or production selection |

Keep each row tied to its own revision, host and workload. Do not pool percentiles, treat modeled working space as measured storage, or quote a development-build result as a delivery measurement.

## What runs now and what remains external

Runnable on a disposable Linux host with at least 4 GiB free disk and RAM: the stored `pilot`, `pressure` and `small` modes in [stored-load.md](stored-load.md#reproduce-on-linux), the mixed-domain isolation test, the finite outcome model and the two Python checks above. The default test suite skips the opt-in timing loop.

Still outstanding: authorization and funding for dedicated capacity; completion and qualification of indexed record storage ([#646](https://github.com/martinthommesen/Bloody-OpenMSP/issues/646), [#752](https://github.com/martinthommesen/Bloody-OpenMSP/pull/752)); stored Medium, Reference and Stress runs; realistic long histories and retention; live migration and failover; concurrent durable workers; enforced fairness and connection limits; and independent operator acceptance. Mark these pending until evidence exists.

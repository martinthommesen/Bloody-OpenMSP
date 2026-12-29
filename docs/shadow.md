# Compare independent monitoring streams

Use a parallel comparison to check whether two collectors report the same service condition and whether the candidate notices failures and recoveries promptly. A warehouse can compare temperature alarms with a separate sensor. A network operator can compare interface availability with an independent test source. Use only approved synthetic inputs in a disposable environment.

**A passing report describes one bounded exercise. No comparison or review switches production traffic, suppresses alerts or changes a monitor.** See the [service plan](service-platform.md#before-any-monitoring-cutover) for the evidence needed outside this workflow.

Use a [fresh private database](../README.md#try-a-private-local-database) with a new path for this revision. The [current store format](architecture.md#storage-protection) keeps authenticated [lookup indexes](../kernel/lookups.blood) in each partition and groups evidence by entity, lane and interval range. The store rejects earlier formats even when no comparisons have been recorded. Keep the original store and binary together if you need its history. The application provides no migration or automatic reset.

Use [Parallel runs](shadow-workspace.md) for the browser workflow. The examples below use typed commands and the same evidence and review rules.

## Choose the measurement

1. Choose one active [company site](sites.md). Enroll a [native monitor](monitoring.md) with a threshold, a stable resource URI, a collector actor, a known polling interval and a policy revision.
2. Identify an independent reference feed reporting the same condition. Give it a distinct authenticated worker identity and a stable feed ID and revision. The software checks the actor and ID. The enrolling administrator must verify that the two producers actually use independent observations and equivalent service definitions. A differently named copy of one stream provides no independent evidence.
3. Choose an interval equal to the candidate monitor cadence. Schedule complete intervals for every entity. Allow enough time for the monitor's consecutive firing and recovery rules. Include quiet operation, impairment and recovery. The comparison measures the evaluated alarm condition after those rules.
4. Choose timing budgets before observing results. Keep both producers outside the opening, sealing and review roles. Use a separate reviewer who can inspect the raw intervals.

## Choose a reference for each entity

| `reference_mode` | Source and evidence | What an agreement can establish |
| --- | --- | --- |
| `REPORTED` (default) | An authenticated worker reports a separate evaluator’s alarm states, transitions and observation times. Use an external feed ID that cannot be mistaken for a monitor in this company. | The reported states and transitions match the native monitor across the observed exercise. The platform cannot establish how the separate producer collected or evaluated those readings. |
| `ENROLLED` | A second enrolled monitor supplies the reference through its own worker. Both monitors use the Blood evaluator. Direct reference reports are forbidden. | Different collectors or adapters can agree while sharing the same runtime. Common defects can affect both. This mode cannot validate the evaluator against an independent implementation. |

Each enrolled monitor must be enabled at the chosen site and match its exact revision, source actor, resource URI, metric key and cadence. Both measured conditions must use the same impact, kind, unit, explicit maximum, trigger direction, trigger and clear value. Two native adapters must identify the same interface metric. Their local keys can differ. Two declared measures must use the same key. The software rejects a declared value paired with a native interface metric. Check the physical measurement, interface mapping and collection independence separately.

Consecutive fire and clear counts can differ to exercise detection and recovery delay. History length and stale-time settings can differ. Inspect the two profiles before interpreting results. If either enrolled source changes during the comparison, seal the report to preserve the evidence and start a new run.

## Start a synthetic comparison

Send [StartShadowComparison](reference/shadow.md#startshadowcomparison) as the company administrator or provider owner. Replace the synthetic site, timestamps, resource URI and monitor binding with the enrolled values. Start no earlier than server time and strictly after site resumption. Times are Unix seconds.

```json
{
  "tenant_id": "acme",
  "idempotency_key": "cold-room-trial-1",
  "plan": {
    "site_id": "north",
    "starts_at": 1900000000,
    "ends_at": 1900000250,
    "policy": {
      "interval_secs": 5,
      "minimum_duration_secs": 250,
      "max_skew_secs": 1,
      "max_receipt_delay_secs": 2,
      "max_detection_lag_secs": 1,
      "max_recovery_lag_secs": 1
    },
    "entities": [{
      "key": "cooler",
      "resource_uri": "urn:asset:cooler",
      "reference_mode": "REPORTED",
      "reference": {"source_actor":"reference-1","feed_id":"proof-01","revision":3,"metric_key":"running"},
      "candidate": {"source_actor":"source-1","feed_id":"registered-monitor-id","revision":1,"metric_key":"ready"}
    }]
  }
}
```

The plan is frozen. The returned `comparison.id` identifies the run. Its `version` protects cancellation, sealing and review. Evidence arrivals do not change that version. Each enrolled series on either side can have one live reservation through `close_at`.

Every site resumption starts a new collection epoch, even if two resumptions share a Unix second. Renaming a site leaves the epoch unchanged. After resumption, start a new comparison with a fresh key and a window beginning after the resumption second. You can reserve the same series immediately without waiting for the old deadline. If an existing comparison omits `resume_revision` and its site has resumed, treat that run as historical. Its observations and any sealed report remain available for investigation.

A monitor revision also requires a fresh binding. To correct a policy, collect a new run. Before `ends_at`, an administrator outside both streams can [cancel a mistimed run](reference/shadow.md#cancelshadowcomparison). Cancellation retains all prior observations, their counts, the actor, time and reason. It releases only this run’s reservations and never issues a verdict.

| Setting | Limit |
| --- | --- |
| Window | Half-open `[starts_at,ends_at)`, up to 365 days, at least three complete intervals, and at least the positive `minimum_duration_secs` |
| Scope | 1–32 entities and up to 4,096 scheduled entity intervals per lane. A single entity sampled every five minutes fits 14 full days. |
| Cadence | 1–86,400 seconds. End time must be aligned relative to start time. The last allowed close instant is Unix second 9,223,372,036. |
| Skew | Maximum absolute difference between paired observation times, strictly below the cadence. Default 0 seconds. |
| Receipt, detection and recovery budgets | Each allows 0–86,400 seconds and defaults to 30. Equality is timely. |
| Identities | Exact, unpadded single lines. Up to 128 bytes for a site or feed ID, 256 for an actor, 64 for entity and metric keys, and 512 for a resource URI. Revisions must be positive. |

No actor or feed may appear in both lanes, even on different entities. An enrolled feed can report distinct metrics under one revision and actor. A resource and metric cannot be counted twice in a lane.

## Collect both lanes

The [accepted monitor update](../domains/monitoring/readings.blood) supplies the candidate and every `ENROLLED` reference. Each sample is routed by the series reservation and its assigned lane. Either worker may arrive first. Its evidence and the native samples commit or roll back together. An exact retry still present in monitor history cannot duplicate evidence. Distinct observations within the same interval preserve the first reading and flag a conflict once. The monitor continues to collect and process alerts, even if the comparison already records the conflict. Data from before the active collection epoch or a changed binding cannot enter the comparison.

For `REPORTED` only, the reference worker sends [RecordShadowEvidence](reference/shadow.md#recordshadowevidence) once per scheduled entity interval. Echo the precise scope from the plan and reuse the same idempotency key on a transport retry. Receipt time comes from the server.

```json
{
  "tenant_id": "acme",
  "idempotency_key": "cold-room-trial-1-first",
  "comparison_id": "returned-comparison-id",
  "site_id": "north",
  "entity_key": "cooler",
  "resource_uri": "urn:asset:cooler",
  "feed_id": "proof-01",
  "revision": 3,
  "metric_key": "running",
  "reading": {"observed_at":1900000000,"signal":"HEALTHY","notice":"QUIET"}
}
```

`HEALTHY` and `IMPAIRED` represent a known alarm state. `UNKNOWN`, `STALE`, `BASELINE` and `DISCONTINUITY` break continuity. Report the notice actually issued. A healthy-to-impaired transition needs `RAISED` and a recovery needs `CLEARED`. Use `QUIET` (the default) for a stable condition, including a sustained impairment. A repeated alarm and a repeated observation are different findings.

The first observation owns its slot. A fresh submission with identical content marks a duplicate slot. Different evidence marks a conflict. Neither changes the original reading or receipt time. Each flag can be added once. A further redundant reference command with a new key fails. At most two cells per scheduled entity interval are stored and each cell changes at most twice after creation. Timestamps outside the run, future observations and receipts at or after `close_at` are rejected for the reference stream. Native observations outside the window continue normal monitoring without contributing evidence.

## Submit a complete interval

Use [RecordShadowFrame](reference/shadow.md#recordshadowframe) when an independent observer can send every reported condition it owns in one command. Use [RecordShadowEvidence](reference/shadow.md#recordshadowevidence) for individual observations that arrive separately. The native worker still collects its own evidence.

Send one comparison and site, a new idempotency key and 1–32 samples. Include each `REPORTED` entity assigned to this worker exactly once. Omit entities assigned to other workers and all `ENROLLED` references. Echo each resource and binding from the plan. Use the actual observation times. All must belong to the same scheduled interval. For an observer assigned both inputs, the request looks like this.

```json
{
  "idempotency_key": "warehouse-interval-12",
  "comparison_id": "trial-id",
  "site_id": "warehouse",
  "samples": [
    {
      "entity_key": "primary",
      "resource_uri": "urn:asset:primary",
      "feed_id": "external-1",
      "revision": 2,
      "metric_key": "online",
      "reading": {"observed_at": 1900000000, "signal": "IMPAIRED", "notice": "RAISED"}
    },
    {
      "entity_key": "backup",
      "resource_uri": "urn:asset:backup",
      "feed_id": "external-2",
      "revision": 1,
      "metric_key": "online",
      "reading": {"observed_at": 1900000001, "signal": "HEALTHY"}
    }
  ]
}
```

The reply lists the zero-based `interval_index` and each entity’s duplicate and conflict flags in submission order. The server records a single receipt time. An invalid or unassigned reading, a changed source, an exhausted duplicate or a missing member rejects the entire frame. Nothing from it survives a rejection. Retry a lost reply with the exact original body, key and order. A new key can add flags to previously recorded evidence but never replaces a reading. Inspect each returned flag before continuing.

### Measure the cost of submission

In a synthetic loopback trial, a single observer reported 32 conditions over five eight-second intervals. We measured the total time spent submitting the reference readings, excluding the wait for each interval. Each completed trial had 160 timely pairs and 838 audit records after review and restart.

| Submission method | Reference writes | Time across five intervals |
| --- | ---: | ---: |
| One command per reading | 160 | 20.725 s |
| One complete interval per command | 5 | 0.773 s |
| Repeat with a fresh store | 5 | 0.711 s |

An earlier run with individual writes missed the six-second receipt deadline under load. Repeat both methods with the same interval, delay limit and signal schedule on a fresh store. Include one impairment and recovery per condition. Check the sealed report for missing or late evidence before comparing times. These development timings depend on host load and store size.

## How evidence is stored

Each comparison keeps its reference and candidate histories separate. The [storage module](../domains/shadow/storage.blood) groups up to 32 consecutive intervals for a single entity and lane. It stores only populated positions and uses absolute indexes so a missing interval stays missing. The reader checks every column length, slot order and receipt time. It also verifies each observation against the comparison schedule. The store check links each block to its plan, entity, lane and last changed interval.

Each first observation or newly recorded anomaly changes one block revision and appends one journal entry. Each [audit entry](reference/evidence.md#listauditentries) keeps the absolute interval in `seal.member_index`, even after another write to the block. An exact command retry reuses its receipt. To count observations, read the interval pairs or the cancellation totals. The row count in `verify-store` includes the physical blocks.

## Seal and investigate

At `close_at = ends_at + max_receipt_delay_secs` a staff member can [seal the comparison](reference/shadow.md#sealshadowcomparison). Use the returned ID and version. The server rereads every scheduled slot and verifies the active site epoch and monitor revision. An absent slot stays missing. The immutable report includes a separate assessment for each entity with its reference mode. [GetShadowComparison](reference/shadow.md#getshadowcomparison) with `entity_key` pages the evidence, including empty intervals.

- `coverage_bps` counts paired, timely, ordered, known observations with no conflicting or duplicate submissions and within skew. Divide by 100 to obtain percent. Disagreement does not erase coverage. `false_negatives` count intervals with a missed impairment. `false_positives` count intervals with a spurious impairment.
- `detection` and `recovery` count expected reference transitions and matching notices. Lag is the positive difference between server receipt times, or zero for an earlier candidate notice. Pair only within the same reference episode. A late detection leaves the missed intervals visible. `maximum_secs` is absent when nothing matched. `first_problem_at` gives the first anomalous interval start when there is one.
- `INSUFFICIENT` covers missing or unknown evidence, an unavailable or resumed site, a changed monitor, or a clean run without the required exercise. `FAILED` identifies observed discrepancies, timing or notification errors when the sources are current and known. `PASSED` requires all intervals, no discrepancies, a quiet period followed by impairment and recovery, and a healthy end state. Any insufficient entity makes the overall result insufficient. Otherwise any failed entity fails the run.

Use [ReviewShadowReport](reference/shadow.md#reviewshadowreport) with a distinct staff actor. Bind the comparison version and report ID. Record a reason and an opaque evidence reference starting with an ASCII letter or digit, up to 160 bytes. Subsequent characters may include letters, digits, periods, slashes, hyphens or underscores. No link is followed. `CONFIRM` requires a passing report with still-current bindings. `INVESTIGATE` records follow-up against any report. Neither decision alters the result. A rerun creates a separate comparison.

## Reproduce a two-source trial

Use the [interface observations](monitoring.md) with two separate monitors at one synthetic site. Choose `IETF` and `OPEN_CONFIG`, an availability threshold of one sample in either direction on `OPER_UP`, a two-second cadence and a 20-second freshness limit. For each resource give the independent reference worker its own feed ID. Allow one second of skew, three seconds for receipt and two seconds each for detection and recovery.

Run five consecutive intervals. Send independent healthy, impaired, impaired, healthy and healthy reference readings, with notices on entry into impairment and recovery. Use up, down, down, up and up on the candidate interfaces. Repeat each candidate's first down message exactly. It must have no additional effect. Seal each run after the receipt allowance.

| Run | Changes | Observed on the local HTTP server |
| --- | --- | --- |
| 1 | Omit the last IETF reference reading. Keep the OpenConfig candidate up for the first impaired interval. | IETF coverage 80%. OpenConfig coverage 100% with one false negative and two seconds of detection lag. The overall report was `INSUFFICIENT`. Confirmation failed. |
| 2 | Use all readings with their original timestamps relative to the new start. | Both covered five of five intervals. Each matched its one failure and one recovery, with no false positives or negatives. The report `PASSED`. |

Use a third person to investigate the first report and confirm the second. Restart the local server with the same synthetic store. Compare the decoded reports, both review dispositions and the audit chain. The local exercise used 70 HTTP commands including access denials and retries. Its two short windows demonstrate how to reject bad evidence. Production sizing, alert routing and sustained parallel operation need separate evidence.

### Compare two enrolled adapters

1. Enroll two synthetic monitors for `urn:synthetic:asset:uplink` at one site. Use different worker identities. Select `IETF` on the candidate and `OPEN_CONFIG` on the reference, both for interface `uplink`, metric `OPER_UP`, key `ready` and impact `AVAILABILITY`. Use the three-second cadence and a Boolean gauge. Trigger low at zero and clear at one, after one reading each.
2. Use one entity with `reference_mode` set to `ENROLLED`. Put the actual monitor ID in each binding’s `feed_id`, with the enrolled source actor, revision and metric key. Use a window and minimum duration of nine seconds. Choose a receipt budget long enough for local worker scheduling. A `REPORTED` plan with an enrolled monitor ID is rejected.
3. As each worker, submit the format-specific [snapshot](reference/performance.md#recordmonitorsnapshot) for up, down, up in the three respective intervals. Check that the comparison holds three observations on each side. No worker calls `RecordShadowEvidence`.
4. Seal after the receipt deadline. With aligned timestamps and no prior impairment, expect one detected failure, one recovery, 100% coverage and `PASSED`. Have a separate reviewer confirm. Restart and compare the same sealed report. In a new run, omit one source sample and verify the missing interval forces `INSUFFICIENT` and prevents confirmation.

The [native scenarios](../tests/shadow/enrolled.blood) also exercise mixed reference modes in a single plan, overlapping reservations, monitor retries and rejection of manual evidence on an enrolled lane.

### Exercise two enrolled poll workers

Run `blood test tests/shadow/gateways tests/state/shadow/enrolled_poll.blood --engine native`. The [gateway fixture](../tests/shadow/gateways/) opens two ephemeral loopback listeners. Each has its own post-quantum transport identity, bearer fixture, worker and pinned monitor. Both workers have only a monitor destination, with orders, actions and timers disabled. Wall time advances in five-second steps while network deadlines use the live monotonic clock.

An OpenConfig response with the wrong profile revision records a failed poll before the run. Both workers then acquire five aligned intervals from synthetic IETF and OpenConfig sources. The test checks every slot, the two retained histories, independent review, the report after reopening the encrypted database and the audit chain. Both streams still share the Blood evaluator. The [lease model](../tests/state/shadow/enrolled_poll.blood) separately checks disagreement and missing evidence without sending network traffic.

### Compare four monitored ports

Run `blood test tests/shadow/gateways/rehearsal.blood tests/state/shadow/grouped.blood --engine native`. The [collector rehearsal](../tests/shadow/gateways/rehearsal.blood) uses one authenticated loopback listener with distinct IETF and OpenConfig paths and credentials. Each device serves ports named east and west. Four leases share two [RESTCONF reads](restconf.md#share-one-device-reading) per round. There are six rounds, five simulated seconds apart.

The devices lose the two ports in opposite orders. The independent reference worker uses a fixed timetable. It submits all four expected conditions together before collection in even rounds and afterwards in odd rounds, then repeats each submission. With two consecutive observations required to change state, the IETF east and OpenConfig west alarms start at 10 seconds and clear at 20 seconds. The other two start at 15 seconds and clear at 25 seconds.

Check all 24 interval pairs against the retained histories. A separate reviewer can confirm the 30-second exercise. The default hour of evidence is still missing. The timetable checks the collector against known outcomes. It does not measure a second vendor’s evaluator or real device latency.

### Repeat at higher port counts

We also ran the collector in separate worker processes against two synthetic loopback peers. Each peer required mutual TLS and a separate bearer. Each returned a YANG JSON snapshot with the same port names as its counterpart. One scheduled switch fault per manufacturer and a shared outage gave each port two distinct impairments. An independent actor reported the expected schedule in one command per round.

| Ports across both peers | Rounds | Interval | Snapshot requests | Timely pairs | History points |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 7 | 9 seconds | 14 | 112 | 224 |
| 32 | 7 | 12 seconds | 28 | 224 | 448 |

Each port supplied a state and a traffic counter. Only state triggered an alarm. The two runs matched all 32 and 64 expected impairment and recovery cycles respectively. After restarting the service, we paged through every history, checked the stored verdict and verified the encrypted stores. Neither short run meets the default hour of coverage.

For a separate duration check, we collected one port per peer every 30 seconds for an hour. The reference process ran roughly six seconds after each scheduled poll. The report matched all 240 intervals, eight impairments and eight recoveries with at most seven seconds of observation skew. Earlier candidate receipts count as zero lag. This staggered run tests cadence and coverage. Measure simultaneous receipt timing separately.

### Check staggered deadlines

For a 32-port run, set `monitor_concurrency` to 16, `max_per_cycle` to 32 and the fixed rate to 15 seconds. Split the sources evenly between IETF and OpenConfig. In a synthetic run, we delayed both peers by 2.7 seconds on their first replies, then by 60 milliseconds. The first `--once` cycle collected 32 readings in two groups. The [monitor deadlines](monitoring.md#choose-the-polling-schedule) were 15 and 17 seconds from the start. The next single cycle at 15 seconds collected 16. The other 16 were still on time.

We then ran a continuous worker with a 1,250 ms pause between cycles. The seven intervals yielded 224 timely pairs and 448 history points across 28 requests. Check the readings in each interval, including the second group's history, before concluding that a cycle with fewer observations lost data. The [sweep model](../tests/state/monitoring/staggered.blood) reproduces the two deadlines on a simulated clock.

### Run for an hour with two collectors

Use disposable stores and loopback peers. These measurements used Linux, Blood 0.0.23 and store format 23. Each row represents a separate hour.

1. Split the ports evenly between synthetic IETF and OpenConfig switches. Give the candidate and reference separate workers, two devices per worker, separate credentials and [grouped reads](restconf.md#share-one-device-reading). Reverse the vendor format for each reference port. Use a 30-second fixed rate, 128 retained points per series, 95 seconds of freshness and a single reading to change the availability alarm. Also collect a traffic counter.
2. Use 120 intervals and a minimum duration of 3,600 seconds. Set `reference_mode` to `ENROLLED`. Allow 25 seconds for receipt and 12 seconds each for skew, detection and recovery. Give each worker capacity for all its ports, up to 16 concurrent claims, and a 2.8-second cycle pause. Run both continuously. Start the second worker about 1.3 seconds after the first.
3. Number ports and intervals from zero. For port `j`, mark these intervals down on both devices. Keep all others up. Ranges include both ends. The symbol `%` gives the remainder.

   | Event | Intervals |
   | --- | --- |
   | First device loss | `1 + j % 2` |
   | Shared loss | `4` |
   | Staggered loss | `8 + j % 5` through `9 + j % 5` |
   | Device interruption | `24 + j % 2` through `28 + j % 2` |
   | Shared interruption | `48` through `54` |
   | Staggered loss with joint recovery | `105 + j % 6` through `114` |

4. Seal after the receipt deadline. Check the six failures and recoveries per port and the two series per monitor. Review as a separate actor. Reopen the store and compare the sealed report, [company coverage](reference/shadow.md#getshadowcoverage), every history point and the audit chain.

| Port pairs | Timely intervals | Failures and recoveries matched | Largest skew | Maximum detection / recovery delay | History points |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 960 | 48 each | 3 s | 1 s / 1 s | 3,840 |
| 16 | 1,920 | 96 each | 4 s | 1 s / 0 s | 7,680 |

Both runs made 480 snapshot requests. Neither reported a false positive or negative. The reopened stores had 9,862 and 19,718 audit rows respectively. Both lanes used the same evaluator. The default `REPORTED_ONLY` policy therefore counted zero confirmed conditions. With `EITHER`, the candidate half qualified and the other half still lacked a separate reference. In both cases `totals.all_confirmed` stayed false. These runs establish collector behavior against synthetic devices. Keep the existing monitoring service in place during a real comparison.

### Compare 32 ports with a reported reference

Use the six events and time limits above. Keep one continuous candidate worker. Give even-numbered ports to the IETF peer and odd-numbered ports to the OpenConfig peer. In our run they delayed each reply by 1,250 ms and 825 ms respectively. We set `monitor_concurrency` to 16, `max_per_cycle` to 32 and `interval_ms` to 1,250.

Set `reference_mode` to `REPORTED`. Use a second actor to submit one [frame](reference/shadow.md#recordshadowframe) for all 32 ports about 300 ms after each interval starts. Compute the reference state and transition from the schedule alone. Keep the candidate readings out of that calculation. Submit 120 frames, seal after the receipt deadline and review as a third actor.

The two peers served 480 snapshots. All 3,840 pairs were timely. The report matched 192 failures and 192 recoveries with zero false positives or negatives. Maximum skew, detection delay and recovery delay were four seconds each. The default coverage check confirmed 32 of 32 conditions. We reopened the store and checked the sealed report, coverage totals, all 7,680 state and counter points, 23,558 company audit entries and 23,560 journal entries across both partitions.

A schedule can establish whether the comparison counts known transitions correctly. It cannot establish independence or accuracy of a real reference feed. Before switching monitoring systems, repeat the exercise in parallel with the existing evaluator and obtain a separate decision for the actual sites and sources.

## Verify the rules

Start with [the schedule and assessment engine](../domains/shadow/) and its [transaction adapters](../domains/shadow/workflow/). Run `blood test tests/shadow tests/state/shadow tests/monitoring tests/state/monitored_health.blood tests/state/reference.blood --engine native`. The [scenarios](../tests/shadow/) exercise real monitor transitions, source changes, rollback, retries, paging and independent review. The [models](../tests/state/shadow/) call the same production transitions and require exhaustive `Proved` results and exact counts.

| Model | Finite scope and invariant | States | Edges |
| --- | --- | ---: | ---: |
| DeliveryTrial | Twelve service changes across one or two pages and restart. Evaluate live health, signed coverage, tracking revisions and proof age before reporting complete evidence. | 48 | 672 |
| MonitoringCriteria | Eight criteria forms across two roles and two pages. Reject unexpected filters, preserve valid time windows and enforce staff access. | 32 | 320 |
| ConditionCoverage | A monitor in 12 review, replacement and time states, with and without a filter and restart. Only current, confirmed evidence counts. | 48 | 672 |
| ShadowScope | Two lanes, sixteen plan variants. Only distinct and bounded sources can enroll. | 32 | 544 |
| [ShadowEpoch](../tests/state/shadow/epoch.blood) | Rename, suspension, same-second or later resumption with either reference mode, before and after serialized reload. The site epoch controls start replay and reservation conflicts. Cancelling a superseded run leaves both new lanes intact. | 16 | 96 |
| GroupedOutcomes | All combinations of four port outcomes. A missing reading on either side makes the run insufficient while a missed alarm stays visible on the affected port. | 256 | 4,096 |
| ReferenceFrame | Two assigned readings and a second actor. Reject incomplete or mixed intervals, preserve separate times and recheck authority after restart. | 88 | 2,112 |
| [EvidenceBlocks](../tests/state/shadow/storage.blood) | Six interval positions through slot 4,095, either lane, both anomaly flags, both arrival orders and restart. The first value persists and adjacent gaps stay empty. | 192 | 2,112 |
| ShadowCapture | Five prior slot states, seven submissions. The initial reading survives every retry. | 35 | 420 |
| ShadowPatterns | All pairs of four-interval binary traces. Quiet, disagreement and exercised agreement stay distinct. | 256 | 8,192 |
| ShadowEvidence | Twelve changes in each of five slots on both sides. Bad evidence cannot pass. | 120 | 2,160 |
| ShadowLatency | Four eligibility states, either lane delayed, four onset and four recovery delays. Timing boundaries are inclusive. | 128 | 1,664 |
| ShadowAdmission | Ten source conditions and four receipt times. Only a currently bound source can write. | 40 | 560 |
| ShadowCancellation | Four actors, three observation phases and two revisions. Cancellation preserves evidence without a verdict. | 24 | 192 |
| ParallelPoll | Four leased poll outcomes across uninterrupted and restarted trials. A failed poll leaves a gap and retries cannot fill two slots. | 8 | 40 |
| ShadowReview | Eight actor settings, complete or absent evidence and both dispositions. Review never replaces a report. | 32 | 320 |
| EnrolledScope | Twenty-four source and metric choices before and after reload. Both workers and signal definitions are pinned. Enrolled sources cannot submit manual evidence. | 48 | 1,200 |
| EnrolledCycle | Nine trial outcomes, either worker arriving first, restart and both decisions. Extra readings continue updating alarms. Gaps, conflicts and drift cannot earn confirmation. | 72 | 864 |
| EnrolledPoll | Seven delivery scenarios in both arrival orders, with and without reloading during a lease. A failed poll leaves its own lane empty. Replays, stale revisions and other workers cannot edit the result. | 28 | 252 |

An equipment alarm is distinct from a customer notification. This workflow compares collector transitions. It does not assess topology freshness, maintenance suppression or downstream notification delivery. The [maintenance scenario](../tests/shadow/maintenance.blood) checks that suppression and expired topology cannot erase raw disagreement. Test customer impact and routing separately before any operational decision.

These synthetic cases cannot establish real collector independence, production coverage or capacity. Keep the measured report and review available for the accountable operator. Follow [security guidance](../SECURITY.md) for approved sources and evidence retention.

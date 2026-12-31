# Collection, performance and alarms

Check collection schedules, evidence quality and condition lifecycles.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check which technical details stay private when companies share work and the store reopens. Run this command from the checkout root.

```sh
blood test tests/state/alert_audience.blood --engine native
```

## Recognize and resolve alarms

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Alarm audience](../../tests/alarms/audience.blood) | [64 states and 704 edges](../../tests/state/alert_audience.blood) compare customer and operator access across command, page, snapshot and delta reads, including linked shared work and restart. | Administrators must restrict event destinations to trusted provider integrations. |
| [Alarm acknowledgement](../../tests/state/alarm_acknowledgement.blood) | 60 states and 600 edges cover two responders, three starting conditions, current or stale versions and five inputs. Check ownership on claim, repeat and release. Stale and cleared alarms reject before decoding a missing, null or text choice. Rejection preserves both partitions. [Command tests](../../tests/alarms/acknowledgement.blood) check replay after reopening and one queued update for a new claim. | Concurrent writes, external delivery and incident page acknowledgement |
| [Classification filters](../../tests/state/classification_filters.blood) | 36 states and 396 edges combine nine input shapes, two viewers and a second filter across three fields. | Free-text search ranking |
| [Work item filters](../../tests/state/work_filters.blood) | 32 states and 320 edges cross eight input shapes with empty or populated data and a list or disjoint queue. Each state checks six fields through `ListWorkItems`, including rejection, corrected reads and unchanged partitions. [Scenarios](../../tests/work_filters.blood) cover client visibility, combined selectors and a live SLA deadline. | Multiple invalid fields together, simultaneous writes and arbitrary deadlines |
| [Alarm list index](alarm-index.md) | [132 states and 2,112 edges](../../tests/state/alarm_index.blood) check that work, resource aliases and state selections return exactly the alarms whose addresses match. | Index maintenance, concurrent edits and query cost |
| [Alarm resolution](../../tests/state/alarm_resolution.blood) | 48 states and 432 edges across suppression, alias spelling, expiry, conflicting resources, independent fingerprints and three clear paths. | Live third-party monitors |
| [Registered alarm aliases](../../tests/state/condition_identity.blood) | 54 states and 540 edges check three resource spellings on raise and update, a neighboring source or resource or neither, clear, alias removal and receipt replay. Another 12 states and 144 edges check the direct and structured condition inputs. [HTTP scenarios](../../tests/condition_identity.blood) cover separate companies and independent incidents. | Concurrent alias edits and external monitor behavior |
| [Condition identity](../../tests/state/condition_identity.blood) | 48 states and 432 edges over independent source, subject and resource identities, padded event IDs, exact retries and conflicting reuse. | External monitoring product behavior |
| [Optional event text](../../tests/state/transport.blood) | 24 states and 264 edges vary `tenantid`, `data.probableCause` or `data.summary` one at a time. Omission, valid text and empty strings yield 202. Null, Boolean, number, array and object values yield 400 without a write. After acceptance or correction, reopen storage and check that an exact retry returns the same reply and preserves the stored state. [Generated cases](../../tests/cloud_event_strings.blood) preserve Unicode, escapes and whitespace in the event ID, cause and summary. | Combinations of invalid optional fields |
| [Event intake](../../tests/state/transport.blood) | Three alarm states and 16 transitions through HTTP, SQLite, the alarm view and event outbox. Rejects unmapped severities, conflicting retries and incorrect tenant selection. | External delivery, load and unrelated alarms |

## Measure and retain performance

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Monitor enrollment](../monitor-enrollment.md) | [64 states and 704 edges](../../tests/state/monitor_enrollment.blood) cover policy sources, conflicts and restart. [28 states and 252 edges](../../tests/state/monitor_upload.blood) exercise upload, signed confirmation, repeated submission and competing writes through the router. | Deployment configuration and real worker reachability |
| [Collector progress](../../tests/state/collection/progress.blood) | 32 states and 576 edges compare [collector status](../monitoring-workspace.md#check-collector-progress) across monitor and inventory leases, failures, retries, duplicate timing, stale evidence, revision changes, resumption and direct submission. [18 states and 180 edges](../../tests/state/collection/neighbours.blood) compare direct and scheduled neighbour observations, failures, expiry and a changed binding across reload. [HTTP tests](../../tests/workspace/collection/) cover roles and tenant boundaries. | Connectivity and actual equipment recovery |
| [Monitoring workspace](../../tests/state/monitoring_ui/) | Three [finite models](../monitoring-workspace.md#synthetic-checks) cover 120 states and 1,344 transitions across HTTP actions, typed profile revisions and charts. Reject unauthorized or stale actions, preserve profile history and show gaps in trends across six numeric ranges. | Browser layout, collector reliability and production load |
| [Telemetry](../../tests/state/telemetry/) | Five models cover 1,260 states and 21,794 transitions through rates, windows, thresholds, retained evidence and two native adapters. See [scope by model](../telemetry.md#cost-and-verification). | Third-party feed behavior and persistence cost |
| [Raw measurement storage](../../tests/state/telemetry/columnar.blood) | 128 states and 2,432 transitions check missing columns, oversized input, retention rollover, recorded decisions and the next update. [Counter tests](../../tests/telemetry/columnar.blood) include full-width values and restart. [Monitor reload](../../tests/state/monitoring/restart.blood) covers 10 states and 60 edges across five record shapes and one or two retained points. Invalid history blocks reads and retries without writes. Restoring the valid partition preserves the pending streak. An exact retry changes nothing and the next low reading raises one alert. The [record tests](../../tests/telemetry/restart.blood) check the stored string and failed replacement. | Real device clock accuracy, disk recovery and concurrent writers |
| [Retained performance](../../tests/state/performance/) | Four models cover 1,125 states and 26,888 transitions through [exact means, retention, configuration and presentation](../performance-history.md#storage-and-checks). For each intact history, the [retention model](../../tests/state/performance/retention.blood) checks that RAW and SUMMARY reject a start one second ahead and accept the current second without changing stored data. | Real collector cadence, clock changes between reads, total revision count and deployment throughput |

## Collect from workers and peers

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [RESTCONF collection](../restconf.md) | [52 binding states and 780 edges](../../tests/state/yang_source.blood) plus [64 response states and 1,152 edges](../../tests/state/yang_reply.blood) cover interface and equipment resources and their request and response constraints. [Native test](../../tests/yang/network.blood) | Accuracy of vendor clocks and the age of each underlying device reading |
| [Collector principal](../../tests/state/feed_authority.blood) | 12 states and 60 edges check push, claim and completion with matching and unrelated actors. Only a worker can supply evidence, even when an owner shares the name. | External identity provisioning |
| [Concurrent reads](../../tests/state/concurrent_feeds.blood) | 48 states and 432 edges cross six settings, two cycle sizes and four combinations of remaining capacity. [24 states and 192 edges](../../tests/state/monitor_batches.blood) drive the real worker through two reservation rounds, failures, remaining capacity and recovery against simulated stores. [Overlap](../../tests/worker/concurrent.blood) and [network](../../tests/worker/feed_network.blood) tests exercise actual scoped tasks. | Available execution threads, host load and remote latency |
| [Feed recovery](../../tests/state/feed.blood) | 24 states and 312 edges check the worker at 12 source outcomes, each with and without a fresh retry. Rejected replies contribute no performance samples. | Peer identity and real network scheduling |
| [Polling leases](../../tests/state/collector.blood) | 64 states and 704 edges cover original and restarted ownership, stale evidence, changed settings, site suspension and failed read receipts. | Process scheduling and link reliability |
| [Simultaneous readings](../../tests/state/monitoring/frame.blood) | 76 states and 1,116 edges across two models. Authorization, ordering, replay and restart preserve atomic writes. [Redundant paths](../../tests/state/monitoring/failover.blood) switch in either input order without a temporary outage. | Distinct acquisition instants, collector coordination or unbounded fan-out |

## Schedule and maintain monitors

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Monitor cadence](../monitoring.md#choose-the-polling-schedule) | [36 states and 396 edges](../../tests/state/monitoring/cadence.blood) check both schedules, exact boundaries, duplicate reports, slow reads, expired leases, failures and restart. [16 editor states and 96 edges](../../tests/state/monitoring/cadence_form.blood) exercise both channels and draft resizing. | Host clock changes, external rate limits and worker throughput |
| [Staggered poll sweeps](../../tests/state/monitoring/staggered.blood) | 20 states and 140 transitions cross five arrival times with both request orders and a restart. Check each group's next deadline, earliest due selection and exclusion of active leases. | Scheduler delays and round-trip time to a device |
| [Polling several sources](../../tests/state/monitoring/sweep.blood) | 40 states and 480 transitions. A lease applies once, and a rejected feed cannot refresh a different series. [Carrier switch](../../tests/monitoring/sweep_switch.blood) checks simultaneous and staggered readings in both arrival orders. | Arbitrarily delayed peers and observations split across commands |
| [Measured health](../../tests/state/monitored_health.blood) | 48 states and 336 transitions check three feed formats, acceptance, visibility loss, acknowledgement and verified recovery. | Delivery dependencies and redundant paths |
| [Monitor revisions](../../tests/state/monitor_revisions.blood) | 40 states and 320 transitions check history on edit, active alert protection, revisions and source binding. | Simultaneous edits |
| [Collection pauses](../../tests/state/collection_windows.blood) | 24 states and 144 transitions at resumption check delayed evidence, missing readings, streaks and active alarms. | Clock synchronization between sites |

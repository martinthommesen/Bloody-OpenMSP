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
| [Alarm audience](../../tests/alarms/audience.blood) | [Alarm audience model](../../tests/state/alert_audience.blood) compares customer and operator access across command, page, snapshot and delta reads, including linked shared work and restart. | Administrators must restrict event destinations to trusted provider integrations. |
| [Alarm acknowledgement](../../tests/state/alarm_acknowledgement.blood) | Ownership on claim, repeat and release; stale and cleared alarms reject before decoding a missing, null or text choice, and rejection preserves both partitions. [Command tests](../../tests/alarms/acknowledgement.blood) check replay after reopening and one queued update for a new claim. | Concurrent writes, external delivery and incident page acknowledgement |
| [Classification filters](../../tests/state/classification_filters.blood) | Input shapes, viewer differences and a second filter across fields. | Free-text search ranking |
| [Work item filters](../../tests/state/work_filters.blood) | Empty or populated data and a list or disjoint queue across input shapes; each state checks `ListWorkItems` fields, including rejection, corrected reads and unchanged partitions. [Scenarios](../../tests/work_filters.blood) cover client visibility, combined selectors and a live SLA deadline. | Multiple invalid fields together, simultaneous writes and arbitrary deadlines |
| [Incident pages](incident-queue.md) | [IncidentPages](../../tests/state/incident_index.blood) compares authorized results after a clock or record change and a partition round trip. Three readers × eight scenarios, 24 states and 192 edges. | Arbitrary edit sequences, multiple policies, SQL rollback and cost. Separate native checks exercise the page boundary, fresh detail open, clock limits, growth fixtures and local store. |
| [Work and alarm filters](../../tests/state/desk_filters.blood) | Combine seven filters, six input forms and four contexts. Operators query empty and populated lists. Clients see only shared work and other tenants cannot query the selected company. Invalid types fail before selection. Corrected reads preserve both partitions and return the expected rows and count. [Native tests](../../tests/desk_filters.blood) check resource aliases, ticket IDs, literal padded/control/NBSP ID filters, empty search and live breach totals. | Concurrent changes, arbitrary search text and larger page sets |
| [Alarm list index](alarm-index.md) | [Alarm list index model](../../tests/state/alarm_index.blood) checks that work, resource aliases and state selections return exactly the alarms whose addresses match. | Index maintenance, concurrent edits and query cost |
| [Alarm resolution](../../tests/state/alarm_resolution.blood) | Suppression, alias spelling, expiry, conflicting resources, independent fingerprints and three clear paths. | Live third-party monitors |
| [Alarm identity](../../tests/state/alarm_grouping_identity.blood) | 66 states and 990 edges cross source, target and fingerprint with eleven input forms and presence of an external ID. Check refusal, correction, one page and an exact retry after reload. [Command checks](../../tests/alarms/grouping_identity.blood) exercise active target changes, malformed stored sources and retries after disabling the reporter. | Concurrent connector edits and real source identity |
| [Registered alarm aliases](../../tests/state/condition_identity.blood) | Resource spellings on raise and update, a neighboring source or resource or neither, clear, alias removal and receipt replay; the event scope model checks direct and structured condition inputs, rejecting invalid scope without writes. [HTTP scenarios](../../tests/condition_identity.blood) cover separate companies and independent incidents. | Concurrent alias edits and external monitor behavior |
| [Condition identity](../../tests/state/condition_identity.blood) | Independent source, subject and resource identities, padded event IDs, exact retries and conflicting reuse. | External monitoring product behavior |
| [Optional event text](../../tests/state/transport.blood) | For `tenantid`, `data.probableCause` and `data.summary` one at a time: omission, valid text and empty strings yield 202; null, Boolean, number, array and object values yield 400 without a write. After acceptance or correction, reopening storage and an exact retry returns the same reply and preserves stored state. [Generated cases](../../tests/cloud_event_strings.blood) preserve Unicode, escapes and whitespace in event ID, cause and summary. | Combinations of invalid optional fields |
| [Event intake](../../tests/state/transport.blood) | HTTP, SQLite, the alarm view and event outbox; rejects unmapped severities, conflicting retries and incorrect tenant selection. | External delivery, load and unrelated alarms |

## Measure and retain performance

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Monitor enrollment](../monitor-enrollment.md) | [Monitor enrollment checks](../../tests/state/monitor_enrollment.blood) cover policy sources, conflicts and restart. [Monitor upload checks](../../tests/state/monitor_upload.blood) exercise upload, signed confirmation, repeated submission and competing writes through the router. | Deployment configuration and real worker reachability |
| [Collector progress](../../tests/state/collection/progress.blood) | Compare [collector status](../monitoring-workspace.md#check-collector-progress) across monitor and inventory leases, failures, retries, duplicate timing, stale evidence, revision changes, resumption and direct submission. [Neighbour observation checks](../../tests/state/collection/neighbours.blood) compare direct and scheduled neighbour observations, failures, expiry and a changed binding across reload. [HTTP tests](../../tests/workspace/collection/) cover roles and tenant boundaries. | Connectivity and actual equipment recovery |
| [Monitoring workspace](../../tests/state/monitoring_ui/) | Finite [models](../monitoring-workspace.md#synthetic-checks) cover HTTP actions, typed profile revisions and charts; reject unauthorized or stale actions, preserve profile history and show gaps in trends across numeric ranges. | Browser layout, collector reliability and production load |
| [Telemetry](../../tests/state/telemetry/) | Models cover rates, windows, thresholds, retained evidence and native adapters. See [scope by model](../telemetry.md#cost-and-verification). | Third-party feed behavior and persistence cost |
| [Raw measurement storage](../../tests/state/telemetry/columnar.blood) | Missing columns, oversized input, retention rollover, recorded decisions and the next update; [Counter tests](../../tests/telemetry/columnar.blood) include full-width values and restart. [Monitor reload](../../tests/state/monitoring/restart.blood) covers record shapes and retained points. Invalid history blocks reads and retries without writes; restoring the valid partition preserves the pending streak; an exact retry changes nothing and the next low reading raises one alert. The [record tests](../../tests/telemetry/restart.blood) check the stored string and failed replacement. | Real device clock accuracy, disk recovery and concurrent writers |
| [Retained performance](../../tests/state/performance/) | See [exact means, retention, configuration and presentation](../performance-history.md#storage-and-checks). For each intact history, the [retention model](../../tests/state/performance/retention.blood) checks that RAW and SUMMARY reject a start one second ahead and accept the current second without changing stored data. | Real collector cadence, clock changes between reads, total revision count and deployment throughput |

## Collect from workers and peers

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [RESTCONF collection](../restconf.md) | [Binding model](../../tests/state/yang_source.blood) plus [response model](../../tests/state/yang_reply.blood) cover interface and equipment resources and their request and response constraints. [Native test](../../tests/yang/network.blood). | Accuracy of vendor clocks and the age of each underlying device reading |
| [Collector principal](../../tests/state/feed_authority.blood) | Push, claim and completion with matching and unrelated actors; only a worker can supply evidence, even when an owner shares the name. | External identity provisioning |
| [Concurrent reads](../../tests/state/concurrent_feeds.blood) | Settings, cycle sizes and remaining capacity; [Monitor batches](../../tests/state/monitor_batches.blood) drive the real worker through reservation rounds, failures, remaining capacity and recovery against simulated stores. [Overlap](../../tests/worker/concurrent.blood) and [network](../../tests/worker/feed_network.blood) tests exercise actual scoped tasks. | Available execution threads, host load and remote latency |
| [Feed recovery](../../tests/state/feed.blood) | The worker across source outcomes, each with and without a fresh retry; rejected replies contribute no performance samples. | Peer identity and real network scheduling |
| [Polling leases](../../tests/state/collector.blood) | A single claim with one variation, including a partition reload, a revised monitor or a suspended site. Vary expiry, worker and lease independently. Compare with the [three-process exercise](dependencies.md#restart-the-server). | Concurrent collector scheduling, link reliability and arbitrary sequences of changes |
| [Simultaneous readings](../../tests/state/monitoring/frame.blood) | Authorization, ordering, replay and restart preserve atomic writes. [Redundant paths](../../tests/state/monitoring/failover.blood) switch in either input order without a temporary outage. | Distinct acquisition instants, collector coordination or unbounded fan-out |

## Schedule and maintain monitors

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Monitor cadence](../monitoring.md#choose-the-polling-schedule) | [Cadence checks](../../tests/state/monitoring/cadence.blood) cover both schedules, exact boundaries, duplicate readings, slow reads, reclaimed leases and failures, with an optional partition reload after the second claim. [Cadence editor checks](../../tests/state/monitoring/cadence_form.blood) exercise both channels and draft resizing. | Process restart, host clock changes, external rate limits and worker throughput |
| [Staggered poll sweeps](../../tests/state/monitoring/staggered.blood) | Five arrival times with both request orders and an optional partition reload after the reports; check each group's next deadline, earliest due selection and exclusion of active leases. | Process restart, scheduler delays and round-trip time to a device |
| [Polling several sources](../../tests/state/monitoring/sweep.blood) | A lease applies once, and a rejected feed cannot refresh a different series. [Carrier switch](../../tests/monitoring/sweep_switch.blood) checks simultaneous and staggered readings in both arrival orders. | Arbitrarily delayed peers and observations split across commands |
| [Measured health](../../tests/state/monitored_health.blood) | Feed formats, acceptance, visibility loss, acknowledgement and verified recovery. | Delivery dependencies and redundant paths |
| [Monitor revisions](../../tests/state/monitor_revisions.blood) | History on edit, active alert protection, revisions and source binding. | Simultaneous edits |
| [Collection pauses](../../tests/state/collection_windows.blood) | Delayed evidence, missing readings, streaks and active alarms at resumption. | Clock synchronization between sites |

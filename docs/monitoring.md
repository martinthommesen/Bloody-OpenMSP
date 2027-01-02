# Collect and interpret measurements

A monitor watches one resource at a [company site](sites.md). Collect a typed value from a temperature controller or select operational status and counters from an enrolled network feed. The same [metric engine](telemetry.md) checks continuity, evaluates thresholds and retains evidence. The [command reference](reference/performance.md) lists required fields and permissions.

Use the [operator workspace](monitoring-workspace.md) to inspect alerts, view charts and configure measurements in the browser.

## Enrol a source

For 1 to 128 planned registrations under one policy, [review and enroll a batch](monitor-enrollment.md). Each monitor gets its own identity and empty history.

An owner or company administrator chooses an active site, a unique monitor code, a resource identifier and a collector. Use the exact authenticated worker actor for `source_actor`. Only a worker can push, claim or complete a measurement. An owner with a matching name cannot act as that worker. Keep each actor and credential dedicated to its source and company. A monitor definition contains no credential or executable address. A resource identifier names a thing and is never fetched. Bind a stable identifier. An existing alias resolves at registration.

Send `RegisterMonitor` after replacing the site ID and actor. This example measures temperature in tenths of a degree Celsius with an unsigned offset of 500. Thus 580 means 8°C. Choose the same scale at the producer. With fresh observations every 30 seconds, three readings at or above 8°C raise a performance alert. Two at or below 5°C clear it.

```json
{
  "tenant_id": "acme",
  "site_id": "site-id",
  "code": "north-cooling",
  "name": "North dock temperature",
  "resource_uri": "urn:acme:cooler:12",
  "source_actor": "cooling-feed",
  "idempotency_key": "north-cooling-first",
  "profile": {
    "format": "DECLARED", "channel": "PUSH", "interval_secs": 30,
    "measures": [{
      "key": "temperature",
      "impact": "PERFORMANCE",
      "policy": {
        "kind": "GAUGE", "unit": "tenths_c_offset_500", "max_value": 2000,
        "stale_after_secs": 90, "history_limit": 120,
        "threshold": {"direction": "HIGH", "trigger": 580, "clear": 550, "fire_after": 3, "clear_after": 2}
      }
    }]
  }
}
```

Save `monitor.id` and `monitor.version`. A profile contains 1 to 16 distinct lowercase metric slugs. The interval is 1 to 86,400 seconds. Each metric's freshness period must exceed the interval. Set `AVAILABILITY` for a failure signal and `PERFORMANCE` for a degraded condition. Both require thresholds. Use `INFORMATIONAL` without a threshold for a chart alone. `PUSH` accepts measurements from the assigned actor. A `POLL` profile rejects pushes and needs a separately configured polling worker. Registration alone contacts no peer.

To retain trends beyond the raw sample limit, enable [performance summaries](performance-history.md) in the profile. Every measurement can retain a bounded set of UTC segments. Counter rates keep the full elapsed time between valid observations.

## Send a complete reading

Use `RecordMonitorSnapshot` as the enrolled collector. Substitute the ID, version and the actual Unix observation second. Omit the idempotency key. Identical retained readings replay without a second write. Each accepted snapshot updates all measures atomically. If any member fails, none advance.

```json
{
  "monitor_id": "monitor-id",
  "expected_version": 1,
  "observed_at": 1800000000,
  "values": {"temperature": {"value": 576}}
}
```

Provide every declared key exactly once. An empty object for a measure means the producer could not obtain a value. Counters may include `discontinuity_ns`. Use a different key or revision when changing the source's units. Future or expired new samples fail, as do samples preceding the revision. Suspending a site stops collection. On resumption, take a fresh measurement **after** the resumption second. Counter rates and consecutive confirmations start over. Any already firing alert still needs measured recovery.

## Submit simultaneous readings

Use `RecordMonitorFrame` when a collector measures multiple resources at the same instant. For example, a primary circuit can fail just as its backup starts carrying traffic. Recording the two changes separately can temporarily make both paths appear down. A frame records all changes before assessing affected services once. Each monitor retains its own profile, thresholds, history and alerts.

```json
{
  "observed_at": 1800000000,
  "readings": [
    {"monitor_id": "primary-id", "expected_version": 1, "values": {"ready": {"value": 0}}},
    {"monitor_id": "reserve-id", "expected_version": 1, "values": {"ready": {"value": 1}}}
  ]
}
```

Include 1 to 128 distinct push monitors from one company assigned to this worker. Use the same complete `values` or `snapshot` as for an individual reading. The server processes monitors in ID order. A stale version, invalid reading, suspended site or unauthorized monitor aborts the whole frame. Omit the idempotency key. Retry the same set and timestamp after an uncertain response. A full replay of retained samples returns `duplicate: true` and zero new samples. A mix of new and already recorded readings fails.

Keep redundant paths together. Separate frames, separate collectors and polled measurements make independent assessments. Never combine readings from different times to save requests.

## Read an interface feed

For an uplink use a profile like this one. Change `format` to `OPEN_CONFIG` for the other [native snapshot shape](telemetry.md). Supply the matching interface object under `snapshot` in place of `values`. Keep the precise interface name, JSON types, counter width and reset marker required by the format.

```json
{
  "format": "IETF", "channel": "PUSH", "interface_name": "uplink", "interval_secs": 15,
  "measures": [
    {"key": "ready", "metric": "OPER_UP", "impact": "AVAILABILITY",
     "policy": {"kind": "GAUGE", "unit": "boolean", "stale_after_secs": 60,
       "threshold": {"direction": "LOW", "trigger": 0, "clear": 1, "fire_after": 2, "clear_after": 2}}},
    {"key": "received", "metric": "IN_OCTETS", "impact": "INFORMATIONAL",
     "policy": {"kind": "COUNTER", "unit": "octets", "stale_after_secs": 60}}
  ]
}
```

## Review a signal

- Operators and administrators use `GetMonitor` and `ListMonitorAlerts`. Acknowledgement records a person, time and any operator note. It leaves the alarm active. Lost visibility makes health unknown even if an alert is still firing.
- Use `GetPerformanceHistory` with `metric_key` and the optional inclusive `since` second. The window describes all matching retained points across pages. A truncated series has already discarded older points. Read the exact fractions in [the window guide](telemetry.md).
- `UpdateMonitor` requires the current version, a reason and a change. Resolve firing conditions first. A new version starts new histories even on a name change. Supply `profile_version` to query an older history. To move a monitor or change its collector, use a distinct registration.
- A customer with `VIEW` at this site can use `GetSiteHealth`. The response omits raw data and equipment IDs. Within a monitor, one confirmed performance fault establishes degradation even if another performance reading expires. An unknown availability signal can still hide an outage. Across enabled monitors, a confirmed availability failure takes precedence, then uncertainty, then performance degradation. Missing, stale and unconfirmed signals count as unknown. No monitors, or only informational measures, cannot establish health. A resource alarm alone cannot prove a service outage where another path could carry traffic.

Keep the [local storage limits](architecture.md#trade-offs) in mind. Each measure keeps a bounded number of points. The audit journal, previous versions and alert records grow with use. Use synthetic feeds, measure the complete write path and verify independent results before making an operational decision.

## Schedule collection

Choose `POLL` when the provider needs to collect evidence on a schedule. Choose the JSON envelope below or an [approved RESTCONF resource](restconf.md) for IETF and OpenConfig interfaces. Use an explicit feed, a dedicated authenticated account and a separate credential for each supplier. There is no peer enumeration or address discovery. A monitor can select neither a host nor a credential.

Run the [operations worker](worker.md) with a private deployment profile like this. Replace all synthetic values with the matching local test fixture. Choose the exact current monitor ID and version. Configure the private key, certificate and trust root per the [transport guide](transport.md).

```json
{
  "tenant_id": "acme", "actor": "cooling-feed",
  "actions": false, "orders": false, "timers": false,
  "interval_ms": 1000, "max_per_cycle": 4,
  "peers": [{
    "kind": "monitor", "id": "monitor-id", "version": 1,
    "path": "/feeds/north-cooling",
    "secret_ref_uri": "openbao://tenants/acme/cooling",
    "credential_env": "OPENMSP_WORKER_KEY_COOLING",
    "client": {
      "address": "127.0.0.1:8443", "timeout_ms": 5000,
      "identity": {"peer_name": "feed.test", "trust_root": "ca.der",
        "certificate": "client.der", "private_key": "client.key.der"}
    }
  }]
}
```

For an envelope feed the peer uses the exact configured path. It receives an authenticated `GET` with `X-OpenMSP-Monitor`, `X-OpenMSP-Revision` and `Cache-Control: no-cache`. It must return HTTP 200 with at most 65,536 bytes of UTF-8 JSON. A redirect fails. Use the actual measurement second and repeat the resource, company and profile binding. Select `values` or `snapshot` according to the profile.

```json
{
  "tenant_id": "acme", "monitor_id": "monitor-id", "profile_version": 1,
  "resource_uri": "urn:acme:cooler:12", "observed_at": 1800000000,
  "values": {"temperature": {"value": 576}}
}
```

By default, each round claims the earliest due eligible monitor in the supplied set. To reserve up to 16 at once, configure [concurrent collection](worker.md#poll-several-monitors-at-once). A 45-second lease keeps another collector from making the same claim. The worker closes the transaction before sending. Completion checks the actor, monitor, version, site revision and unexpired lease. A site edit invalidates outstanding leases. Replace the worker pin after a monitor edit.

Read `monitor.poll` in `GetMonitor`. Check the last measurement time separately from the completion time. An exact repeat may complete the poll without refreshing the measurement. Transport errors, non-200 responses and malformed evidence leave the series alone. Retry starts at the configured interval after completion. Consecutive failures double that delay, capped at the longer of five minutes and the normal interval. A crashed worker's lease becomes eligible at expiry and counts as a missed attempt on reclaim. A missing credential before the claim skips the destination. Fix the profile and restart the worker.

[Group interface monitors](restconf.md#share-one-device-reading) to use the same device snapshot for ports reserved together. A collector can only compare simultaneous measurements within one sweep. For more simultaneous inputs, consider a [push frame](#submit-simultaneous-readings).

### Choose the polling schedule

For a `POLL` monitor, `profile.poll_timing` controls the interval between successful reads. Omit it on `PUSH` monitors.

| Timing | When to use it | Next deadline |
| --- | --- | --- |
| `FIXED_RATE` (default) | Align sampling with a measurement window or a parallel comparison. | The first scheduled tick strictly after the report completes. A new source starts its schedule on the first claim. |
| `FIXED_DELAY` | A device needs the whole interval to rest after each response. | One full interval after completion. |

For a 30-second interval, suppose the worker first claims at 12:00:00 and completes at 12:00:04. Fixed rate makes the next read due at 12:00:30. Fixed delay makes it due at 12:00:34. If the next fixed-rate report only completes at 12:01:02, the next claim waits until 12:01:30. There is no backfill. Late completion can leave less than a full interval before a scheduled tick.

The clock belongs to the monitor. Suppose two groups start at 12:00:00 and 12:00:02 with a 15-second fixed rate. If a worker starts at 12:00:15 and finishes its first group before 12:00:17, it sees no more due work. A [continuous worker](worker.md#poll-several-monitors-at-once) collects the second group on a later cycle. Compare each monitor's `poll.next_poll_at` with the actual claim time before treating a difference in cycle counts as a missing reading.

An explicit failure starts backoff at completion in either mode. The retry deadline starts the new fixed-rate schedule after recovery. Reopening the store keeps the saved deadline. Changing the monitor or site revision starts a fresh schedule. Hardware discovery and observed links always wait a full interval after completion.

The schedule is best effort. Worker sleep, queue length, storage contention and peer response time add latency. Size the freshness window accordingly. Separate independent queues when a slow peer might delay another site's checks. Run `blood test tests/worker/feed_network.blood tests/state/collector.blood --engine native` for the loopback supplier and lease scenarios. The native test creates disposable server and client identities without using a live supplier.

## Validate simultaneous collection locally

Run `blood test tests/monitoring/frames.blood tests/state/monitoring --engine native` to check mixed adapters, complete replay, rollback and the moment a backup takes over. Then measure a workload close to yours. Keep setup and verification outside the measured interval.

In a disposable Linux loopback run with Blood 0.0.23 and the v10 store, one worker captured three rounds at each size. The two runs grew separate, encrypted databases through the same sizes. Every monitor had one service, an availability signal and an octet counter. Half used IETF and half OpenConfig at even sizes. All links started up, every fifth link failed, then all links recovered. The service response policies were disabled for this ingestion measurement.

| Monitors | CPU seconds for individual snapshots | CPU seconds for one frame per round |
| ---: | ---: | ---: |
| 10 | 0.558 | 0.076 |
| 32 | 3.944 | 0.326 |
| 100 | 38.593 | 0.551 |

The same development binary handled both paths. Times include the server process for each three-round run. At 100 monitors both stores reopened with 1,319 verified journal entries, matching alert counts, healthy final site status and the expected history lengths on the first and last monitors. This is a single synthetic comparison. It gives no capacity guarantee for WAN polling, active case creation, large existing stores or sustained operation.

### Recheck when history fills

To compare the old row layout and the [checked columns](../domains/telemetry/columnar.blood), use a fresh encrypted database for each version. With development builds on Linux and memory-backed storage, the following loopback run used one direct service per monitor, no action policy and the same IETF/OpenConfig split. Each push frame contained one availability value and one incoming octet counter per monitor. Keep 64 readings per measurement. Fail every fifth interface on frame 2 and every 16 frames thereafter. Recover on the next frame. Use a new observation second on every frame.

Restart the server after frames 3, 16, 32, 48 and 64. Divide the final server process's user plus system CPU seconds by the number of additional interface observations. Measure file size after it exits. Leave provisioning and post-run checks outside that process.

| Format | Interfaces | Total frames | Frames timed | CPU ms per interface observation | Final file bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| v15 | 64 | 72 | 65 to 72 | 9.42 | 9,203,712 |
| v16 | 64 | 72 | 65 to 72 | 3.02 | 7,327,744 |
| v16 | 128 | 128 | 65 to 128 | 3.40 | 23,703,552 |

Both 64-interface runs raised and cleared 65 alerts. The 128-interface run raised and cleared 208. Each store reopened healthy, retained 64 readings on both measures of the first and last interfaces and recognized a full-frame replay as a duplicate without another journal entry. The [restore check](store-recovery.md) verified 9,605 journal entries across both partitions at 64 interfaces and 33,699 at 128. These single runs measure one workload. Journal storage continues to grow as readings rotate.

## Settle a poll sweep

Use [ClaimMonitorSweep](reference/performance.md#claimmonitorsweep) to reserve several due sources in one transaction. Only the enrolled worker may claim them. Use a private list of approved endpoints. Send each request to the corresponding peer without forwarding the lease.

```json
{
  "monitors": [
    {"id": "REPLACE-WITH-PRIMARY", "version": 1},
    {"id": "REPLACE-WITH-STANDBY", "version": 1}
  ],
  "limit": 2
}
```

Read `tasks` from this response. Earlier deadlines take precedence. Ties keep the order of your list. A worker can claim only a due, enabled poll source at its exact revision. New claims also respect active single-poll leases. Each reservation expires after 45 seconds.

Use [ReportMonitorSweep](reference/performance.md#reportmonitorsweep) with the actual observations. Retain each source's own measurement second. Report connection errors explicitly. For example, if a declared primary feed is healthy and the standby peer fails to reply, replace all placeholders and the synthetic time below.

```json
{
  "reports": [
    {"monitor_id": "REPLACE-WITH-PRIMARY", "expected_version": 1, "lease": "REPLACE-WITH-FIRST-LEASE",
     "observed_at": 1800000000, "values": {"ready": {"value": 1}}},
    {"monitor_id": "REPLACE-WITH-STANDBY", "expected_version": 1, "lease": "REPLACE-WITH-SECOND-LEASE",
     "failure": "TRANSPORT"}
  ]
}
```

- Check every `results` item in request order. `COLLECTED` advances history. `DUPLICATE` ends the reservation without refreshing the last measurement. `FAILED` schedules a retry with the poll's backoff policy. `DENIED` leaves the reservation and its evidence untouched.
- A wrong actor, changed revision or expired lease cannot suppress other valid reports. An invalid sample under a valid lease records `UNREADABLE` without applying any of its metrics. A malformed envelope or duplicate monitor aborts the entire request. Correct it before expiry.
- The server processes samples in time order. It evaluates service impacts once per measurement second within the same sweep. A simultaneous change of carrier can preserve connectivity. If the primary failed earlier than the standby recovered, the interruption remains visible. Separate submissions are independent and cannot undo a previously recorded outage.
- If a reply is lost, inspect the source status and history. A second report cannot spend the same lease again. The deployment's worker profile controls all peer locations and credentials.

Run `blood test tests/monitoring tests/state/monitoring tests/state/collector.blood --engine native` with a disposable test environment.

# Performance telemetry and alarms

Use [openmsp.telemetry](../domains/telemetry/) to evaluate **one series per tenant, authenticated source, resource, metric and policy revision**. A reading may be unavailable while an alarm remains active. Show both facts to the operator.

## Integration

The telemetry functions have no host effects. They return typed values and report failures through [Problem](../domains/telemetry/types.blood). The monitor commands own authorization and persistence.

1. Validate the policy with `start(policy)`. Assign a new series on policy or source changes. Use the [monitor commands](monitoring.md) for durable collection. Route outstanding alarms from the old revision for explicit reconciliation.
2. Accept a typed `Sample` or select the configured metric from `read_interface(format,payload,name,observed_at)`. Use `compatible(metric,policy)` to check the kind and unit against the profile. Only the authenticated binding may choose the series and observation time. Enforce the [transport and storage rules](../SECURITY.md).
3. In the [monitor transaction](../domains/monitoring_readings.blood), load the record for the monitor ID, profile version and metric key. Call `recorded_series(row)?` and pass the result to `observe(mut series,sample,now)`. Never accept saved state from a client.
4. For each new sample, call `store_series(mut row,series)?` to prepare the record. Reject a snapshot that mixes new samples and duplicates. Save all accepted records and any `Raised` or `Cleared` alerts in the same transaction. An exact retry of retained samples through [`RecordMonitorSnapshot`](reference/performance.md#recordmonitorsnapshot) adds no measurements or alerts. When a worker submits the same samples under a new lease, [`ReportMonitorPoll`](reference/performance.md#reportmonitorpoll) still completes the lease and sets `next_poll_at`.
5. Use `status(series,now)` for live quality and alarm state. Use `window(series,since,now)` for historical statistics. Neither read acknowledges an alarm or advances the persisted clock.

Example policy for utilization measured in hundredths of a percent

```json
{"kind":"GAUGE","unit":"basis_points","stale_after_secs":90,"history_limit":120,
 "threshold":{"direction":"HIGH","trigger":9000,"clear":8000,"fire_after":3,"clear_after":2}}
```

A sample such as `{"observed_at":30,"value":9100}` contributes one high reading. Three consecutive readings at or above 90% raise the alarm. Two at or below 80% clear it. `LOW` reverses the comparisons. Each limit is inclusive. The limits must be strictly ordered. A value in between cancels a pending streak. Omit `threshold` to collect data alone.

| Setting | Meaning and bounds |
| --- | --- |
| `kind` | `GAUGE` is an unsigned level. `COUNTER` is cumulative and its threshold applies to units per second. |
| `unit` | Defaults to `count`. Use `[a-z][a-z0-9_]{0,47}` for tenant units such as `microseconds`. The gauge units `boolean` and `basis_points` are capped at 1 and 10,000 respectively. |
| `max_value` | Optional positive ceiling on raw values and numeric limits, bounded by the unit cap or `u64.MAX`. No floating point or implicit conversion. |
| `fire_after`, `clear_after` | Each defaults to 1. Range 1 to 65,535. |
| `stale_after_secs` | Defaults to 300. Range 1 to 31,536,000. Counters and streaks longer than one require at least two seconds. Choose a freshness interval longer than the largest expected reporting delay. |
| `history_limit` | Defaults to 120. Range 1 to 256 points, including unavailable reports. |

## Time, retries and counter arithmetic

The service assigns `collection_epoch` from the last site resumption. A change breaks pending streaks and counter continuity while preserving the alarm. Use Unix seconds for source time `observed_at` and server receipt time `now`. Keep receipt time monotone. Calls before the last stored receipt fail. A new sample must satisfy `observed_at <= now` and `now - observed_at < stale_after_secs`. A retained timestamp with identical evidence returns `Duplicate` and current status even after expiry. Different evidence at that timestamp fails with `Conflict`. Older unretained evidence fails with `OutOfOrder`. All rejections leave the series intact.

- A missing value is `Absent`. A missing report becomes `Stale` exactly at expiry. Both hide the current reading, reset the pending streak and preserve any active alarm.
- Counter rates need two consecutive, fresh values. The first reading, first after absence, or first after a gap is a `Baseline`. At receipt of the new point the previous observation must still be fresh.
- A decrease or a changed, added or removed `discontinuity_ns` marks a `Discontinuity` and establishes a new origin. A marker requires a present counter and cannot fall in a later second than its observation. No wrap size is assumed. A reset to a higher value without a changed marker is undetectable.
- Only `Current` readings contribute to crossings or averages. A reading is exactly `whole + remainder / period_secs`. The period is one for gauges and the actual source timestamp difference for counters. Fractional rates survive comparisons, including inclusive low thresholds.

[Window statistics](../domains/telemetry/window.blood) count samples, readings, absences, baselines and discontinuities. The inclusive range `[since,now]` selects intervals by their **ending** timestamp, including the whole interval if its origin was evicted. `truncated` flags a request extending before the earliest retained point after eviction. Min, max and mean are absent when no reading qualifies. The mean weights gauges equally and rates by elapsed seconds. It returns `whole + remainder / divisor` and accumulates divided integers to avoid overflowing a raw sum.

## Declared interface snapshots

[Interface adapters](../domains/telemetry/interfaces/) read filtered YANG JSON from a trusted collector. They perform no network access. Accept at most **65,536 UTF-8 bytes** and 256 interface rows. Select one exact name of 1 to 255 bytes with no surrounding whitespace or ASCII controls. Duplicate names and duplicate fields in consumed objects are rejected. Unknown extensions are ignored. This checks the consumed fields only.

- `Format.Ietf` uses [RFC 8343, section 5](https://www.rfc-editor.org/rfc/rfc8343#section-5). The selected row provides `oper-status` or `statistics`. Statistics require `discontinuity-time`, a nonnegative RFC 3339 instant representable exactly in signed 64-bit nanoseconds. Errors and discards are 32-bit JSON numbers.
- `Format.OpenConfig` uses [OpenConfig interfaces](https://github.com/openconfig/public/blob/master/release/models/interfaces/openconfig-interfaces.yang) (2026-10-05 revision). The selected `state` provides `oper-status` or `counters`. A repeated `state/name` must match the key. Optional `last-clear` is a Unix nanosecond timestamp.
- Under [RFC 7951, section 6](https://www.rfc-editor.org/rfc/rfc7951#section-6), both octet counters and all consumed OpenConfig counters and timestamps use canonical unsigned decimal strings for 64-bit values.

Synthetic reports for `uplink` at Unix second 30

```json
{"ietf-interfaces:interfaces":{"interface":[{"name":"uplink","oper-status":"up",
 "statistics":{"discontinuity-time":"1970-01-01T00:00:10Z","in-octets":"120","out-errors":1}}]}}
```

```json
{"openconfig-interfaces:interfaces":{"interface":[{"name":"uplink","state":{"oper-status":"UP",
 "counters":{"last-clear":"10000000000","in-octets":"120","out-errors":"1"}}}]}}
```

Both yield seven observations. `OPER_UP` is a boolean gauge. Up maps to 1, down and lower-layer-down to 0. Testing, unknown, dormant and not-present produce an `OPER_UP` sample without a value.

For the [uplink profile](monitoring.md#read-an-interface-feed), operators and administrators can use [GetMonitor](reference/performance.md#getmonitor) to find `ready` in `monitor.signals`. Before the first sample, `status.quality` is `ABSENT` and `status.observed_at` is omitted. A sample without a value includes its observation time and reports `ABSENT` until it becomes `STALE` 60 seconds later. In all three cases `monitor.health` is `UNKNOWN`. Two consecutive fresh zeroes confirm `UNAVAILABLE`. On [polled monitors](monitoring-workspace.md#check-collector-progress), `monitor.poll.outcome` can be `COLLECTED` while health is `UNKNOWN`.

`IN_OCTETS`, `OUT_OCTETS`, `IN_ERRORS`, `OUT_ERRORS`, `IN_DISCARDS` and `OUT_DISCARDS` are cumulative counters in octets, errors or discards. Omitted metrics become absent samples. Only use this adapter for snapshots covering the configured metrics. Deliver individual samples for a sparse update stream. A missing interface fails selection and cannot establish recovery.

The optional [performance summary](performance-history.md) keeps exact statistics after raw eviction. It uses the same rate and window semantics as the series. Counter deltas belong to the interval of the final observation. The summary path has its own retention and allocation costs.

## Cost and verification

Updates and reads replay retained transitions in O(history length) time with bounded storage. [Integrity checks](../domains/telemetry/integrity.blood) validate the first retained checkpoint after eviction, but cannot reconstruct discarded facts. Authenticated storage and a stable series binding remain essential. The [native performance test](../tests/telemetry/performance.blood) enforces zero heap allocations and zero buffer copies during status, append with eviction, retry and aggregation on warmed 256-point series. This budget excludes growth, JSON, adapters and persistence. It gives no wall-clock guarantee.

Run `blood test tests/telemetry tests/state/telemetry --engine native`. [Scenarios](../tests/telemetry/) include record codec round trips, near-maximum values, nonfinite input, clock reversal and fractional rates. The [telemetry proof synopsis](verification/collection.md#measure-and-retain-performance) and [state checks](../tests/state/telemetry/) cover the finite model scope.

For a shadow comparison, replay paired synthetic reports offline with identical policies, source times and receipt times. Disable notifications and external writes. Compare quality, streak, latched alarm, transition and exact window fractions after every event, including retries, missing data, reset, restart and staleness. Investigate mismatches at the first divergent point before enabling effects. These finite checks do not cover device behavior, transport, authorization or crash recovery. See [verification](verification.md) for the wider gates.

## How history is stored

The live [series](../domains/telemetry/types.blood) contains typed samples and the decisions the alert rules made when each reading arrived. A query still returns a list of points with units, observation and receipt times, quality and the exact reading. A missing measurement, a measured zero and a counter with no baseline are different observations.

The [monitor registry](../domains/monitoring_registry.blood) stores the series in the `state` field of its encrypted record as a single string with [one column per property](../domains/telemetry/columnar.blood). A missing field, a nested `Series` object or malformed columns cause a 409 conflict after reload. The [restart test](../tests/telemetry/restart.blood) and [command model](../tests/state/monitoring/restart.blood) cover reload rejection and recovery; see the [proof limits](verification/collection.md#measure-and-retain-performance).

The first point in a truncated series may depend on a discarded predecessor. The [integrity checks](../domains/telemetry/integrity.blood) validate the checkpoint using the evidence still available but cannot reconstruct discarded facts.

Use a [fresh database and key](architecture.md#storage-protection) for this format. [Verify a restored store](store-recovery.md) before using it. The verifier also checks series for older monitor revisions. Summary records, counter precision and the public history response retain their independent contracts.

## Replace an execution trace reader

Use the [trace exercise](../evidence/private-install/traces.py) to check a reader handoff after a closed-store restore. Keep the [installation helper](../evidence/private-install/rehearse.py) beside it. Both use a fresh synthetic desk. No model, tool, external collector or billing service runs.

Prepare an isolated, unprivileged [Linux x86-64-v3 lab](deployment/single-server.md#1-receive-two-selected-builds) with Python 3.11+, procfs, private memory-backed `/dev/shm` and at least 64 MiB free on a local SQLite volume. Reserve `127.0.0.1:3000` with forwarding disabled. Start a clean shell without `OPENMSP_*` settings.

[Stage](deployment/native.md#stage-on-the-build-host) and [verify](deployment/native.md#verify-without-blood) one trusted build. Set `STAGE` and `volume` to the canonical absolute paths of its private directory and the lab volume. From the independent build record set `REVISION` to the full source commit, `EXE_SHA` to the executable SHA-256 and `MANIFEST_SHA` to the SHA-256 of `SHA256SUMS`. Run from the reviewed checkout in Bash.

```bash
set +x
set -euo pipefail
umask 077
lab=$(mktemp -d "${volume:?select the lab volume}/traces.XXXXXXXX")
printf 'Private lab %s\n' "$lab"
python3 -I -B evidence/private-install/traces.py "$lab" \
  --stage "${STAGE:?}" "${REVISION:?}" "${EXE_SHA:?}" "${MANIFEST_SHA:?}"
```

1. The worker discards the success body after appending 35 Acme observations. The first reader processes 16 steps and three from the second page. The last processed step is **19**. Using the page end (32) or the current head (35) would skip work.
2. The desk restricts the ticket. Before the first copy, the exercise saves the company, execution ID, step 19 and original snapshot ID together in the private file `$lab/trace-resume.json`. After a verified restore, the same worker retries with a fresh local binding. An identical request must return step 35. A changed request with the same key must fail. The former reader and West client both receive 404 with `execution not found`. The requester receives 403 with `access denied`. West can still read its own step 1 with the same frame ID.
3. The exercise checks the saved record against the original values. The local owner resumes [StreamAgentTrace](reference/automation.md#streamagenttrace) from step 19. Expect steps 20 to 35 once, then an empty page and unchanged store bytes. Only the restored desk takes step 36. Check its arrival from step 35.
4. Compare January 2026 [usage revisions](usage.md#export-verified-usage) with two prompt tokens and one completion token per synthetic Acme step. Expect 70/35 then 72/36, each verified against its own signed statement and CSV row. Never add revisions together.

On any mismatch, stop and preserve the private lab and the separate temporary keys identified by `key-directory` before reboot. Check the original build selection and compare the closed source with `snapshot_id` from `trace-resume.json`. The file records the original Acme execution and step 19 even after the restored copy takes step 36. If it is missing, incomplete or inconsistent, keep the run unverified. Never infer the cursor from a page token or the restored head. Never promote a lab copy or retry in an occupied directory. Dispose of the lab and its temporary keys after review.

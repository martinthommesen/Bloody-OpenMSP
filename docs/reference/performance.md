# Monitoring and performance

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use the [monitoring guide](../monitoring.md) to choose a profile. The [metric engine](../telemetry.md) defines rate calculations, thresholds and freshness.

## RegisterMonitor

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Choose a unique `code`, `name`, `site_id`, resource identity in `resource_uri` and the exact collector `source_actor`. Provide the typed `profile` described in [Monitoring](../monitoring.md). For `channel` set to `POLL`, optional `profile.poll_timing` is `FIXED_RATE` by default. Set it to `FIXED_DELAY` to [wait one interval after each successful read](../monitoring.md#choose-the-polling-schedule). Omit this field for `PUSH`. Returns an enabled `monitor` with an ID and revision. Optional `profile.summary` takes `bucket_secs` and `bucket_limit`. The [retention policy](../performance-history.md#choose-a-retention-policy) limits the interval, segment count and total slots per revision.

## UpdateMonitor

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Supply `monitor_id`, `expected_version` and `reason`. Change `name`, `enabled` or replace `profile` in full. An active alert blocks changes. A revision starts fresh series. Old series remain queryable.

## ListMonitors

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Operators and administrators can read a page of `monitors`, their site names and status, and current signals. Filter by `site_id` or `resource_uri`. The client role cannot see the raw technical inventory.

## GetMonitor

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `monitor_id` for a single `monitor` with its configured policy, live `health` and latest `signals`. Select `profile_version` to retrieve a prior revision under its original name and measurement keys. A historical result has `historical` set to true and omits `signals` and `health`. Restricted to operators and administrators.

## RecordMonitorSnapshot

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

The caller must be a `worker` in this company with the monitor's exact `source_actor`. An owner running `openmsp call` cannot submit a reading. See the [cold-room example](../service-map.md#try-a-monitored-cold-room). Supply `monitor_id`, `expected_version`, `observed_at` in Unix seconds and either `values` or `snapshot`. Repeating an identical retained sample does not fire another alert. The reply reports `samples`, `raised`, `cleared` and `duplicate`.

## GetPerformanceHistory

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Operators and administrators supply `monitor_id` and `metric_key`. Optional `profile_version` selects a historical policy. In both views, `since` sets an inclusive lower bound in Unix seconds. The current second is valid. A future start returns 400.

The default `view` is `RAW`. It returns a page of `points` with the `policy` and the `window` summary across matching retained points.

Use `view` set to `SUMMARY` on a revision with an enabled summary policy to read newest-first `buckets`. Each bucket retains its complete segment if its last acquisition is at or after `since`. The result includes the summary policy, collection timing, site status, profile revision and truncation information. See [response semantics](../performance-history.md#read-the-api).

## ListMonitorAlerts

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Operators and administrators read a page of `alerts`, newest first. Each alert retains the monitor name and measurement policy at firing time and shows the current site name. Filter by `monitor_id`, `site_id` or `status` of `FIRING` or `RECOVERED`.

## AcknowledgeMonitorAlert

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Operators and administrators send `alert_id` and `expected_version` for a firing condition. An optional `note` accepts a single line of up to 150 characters and is required in the workspace. The updated `alert` records who acknowledged it, when and the `acknowledgement_note` if supplied. Only measured recovery can clear the condition.

## GetSiteHealth

Read · Access `any` · Scope `tenant` · Retry `read_only`

Send `site_id` with active `VIEW` rights. Read the aggregate `health` and counts of monitored, unavailable, degraded and unknown equipment signals. This summary omits technical identities and does not establish a service outage.

## ClaimMonitorPoll

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Send a `monitors` array containing 1 to 128 distinct `id` and `version` bindings for explicitly enrolled feeds. The reply counts unavailable bindings and sets `idle` when none is due. Otherwise it includes the monitor, pinned version, `site_id`, `format`, resource identity, a one-use `lease` and its exclusive `expires_at` Unix second. See [scheduled collection](../monitoring.md#schedule-collection).

## ReportMonitorPoll

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

The claiming worker submits `monitor_id`, `expected_version` and `lease` with the snapshot fields of `RecordMonitorSnapshot` or one `failure` of `TRANSPORT`, `REFUSED`, `CREDENTIAL` or `UNREADABLE`. Read `outcome`, `consecutive_failures` and `next_poll_at`. An expired lease cannot report. Omit idempotency keys for both polling commands.

## RecordMonitorFrame

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Supply one Unix `observed_at` second and `readings` for 1 to 128 distinct push monitors enrolled to this worker in the same company. Each row contains `monitor_id`, `expected_version` and either `values` or `snapshot`. [Simultaneous readings](../monitoring.md#submit-simultaneous-readings) advance together. Returns `observed_at`, `monitors`, counts of new `samples`, `raised` and `cleared` alerts, and `duplicate`. Retry all rows together.

## ClaimMonitorSweep

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Supply 1 to 128 enrolled `monitors` bindings, each with an `id` and `version`, and a `limit` from 1 to 16. Receives `tasks` in due order, `idle` and `unavailable`. Each task includes the same private, one-use lease and deadline as [ClaimMonitorPoll](#claimmonitorpoll).

## ReportMonitorSweep

Write · Access `worker` · Scope `tenant` · Retry `no_receipt`

Send 1 to 16 `reports` for distinct monitors. Each has the [single-poll fields](#reportmonitorpoll). The reply contains `results` in request order. Check each `outcome` even on success. A denied or expired lease returns `DENIED` and cannot consume a newer claim. [Settle a poll sweep](../monitoring.md#settle-a-poll-sweep) explains failure handling.

## PreviewMonitorEnrollment

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Use an enabled `template_id` and `expected_version` or an inline `profile` without an interface name. Provide `reason`, `expected_count` and the UTF-8 `csv` from the [enrollment guide](../monitor-enrollment.md). Returns the reviewed policy, normalized targets and file digest in `preview`, plus `review_token`. No collector runs.

## GetMonitorEnrollment

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply an `enrollment_id` to recover the recorded decision and monitor IDs in source order. This is a historical receipt. Use `GetMonitor` for the current settings.

## EnrollMonitors

Write · Access `admin` · Scope `tenant` · Retry `require_key`

Send the [reviewed enrollment](#previewmonitorenrollment) with its `review_token` and a fresh `idempotency_key`. Writes all monitors and their independent series together. Returns `enrollment` with its original review and registered identities. Any conflict rejects the complete file.

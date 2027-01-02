# Alarms and incident response

[Command reference](../reference.md) · [Access and retries](../commands.md)

An alarm records a condition. A work item tracks the response, and a page requests a responder. Each has its own lifecycle. See [the on-call guide](../on-call.md), [recovery verification](../recovery.md) and [the incident scenarios](../acceptance.md).

Only provider operators, administrators and owners can read or manage raw alarms. Equipment alarms create provider-only technical incidents unless they correlate with existing work. Correlation keeps the existing audience for that work. A raw alarm and its responder page stay private. Site access does not grant alarm access. For customer communication see [service cases and notices](../assurance.md).

## IngestAlarm

Write · Access `ingest` · Scope `tenant` · Retry `replay`

Supply `perceived_severity` and either `dedup_fingerprint` or `external_alarm_id`. Include `affected_resource_uri` and `source_connector_binding_id` when available. A matching active fingerprint from the same source updates the alarm. A new unsuppressed alarm can create or reuse an incident. Inspect `alarm`, `deduplicated`, `suppressed_by_maintenance` and `correlated_work_item_id`.

Supply a single-line text fingerprint. Surrounding whitespace is trimmed. Omission or blank text uses the external ID and canonical resource instead. A non-string fingerprint, including `null`, is invalid. Use `source_connector_binding_id` for the reporter and `connector_binding_id` for the target. Each supplied ID must be exact, nonblank, single-line text. Omit the source only for a direct report. A direct report cannot update a connector's alarm or adopt a malformed stored source.

Invalid identities return 400 without consuming a retry key, unknown bindings return 404 and disabled bindings return 409. Omit a target on an update to retain it. An active fingerprint cannot move to another target connector or resource (409). An exact keyed retry returns the saved reply even after the connector is disabled.

Use the [CloudEvents endpoint](../protocols.md#report-an-alarm) for structured events. It sets `cloud_condition` with `source`, `subject` and `fallback_type` and pairs the event ID with a delivery key. The [resolver](../../domains/alarms/condition.blood) checks those fields separately from direct fingerprints and connector bindings. Combining the two modes returns 400.

## GetAlarm

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Pass `alarm_id` to read the current `alarm`, including its state and any linked work.

## ListAlarms

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Returns a page of `alarms`. For `work_item_id`, copy the linked ticket's `id` exactly. A display key such as `INC-1` does not match. Matching is literal: surrounding whitespace, control characters or nonbreaking spaces are not trimmed or normalized and select no alarms. Omit the field or send an empty string to leave this filter open. A non-string value, including `null`, returns 400.

For `affected_resource_uri`, supply a nonblank string. The command trims surrounding whitespace and resolves resource aliases. Use a `states` array containing `RAISED`, `UPDATED` or `CLEARED`. An empty array leaves the state unrestricted; unknown state names are valid strings and select no alarms. Wrong types, including `null`, return 400 before selection.

## AcknowledgeAlarm

Write · Access `operations` · Scope `tenant` · Retry `replay`

Pass `alarm_id`, `expected_version` and the boolean `acknowledged`. True records the first responder and time. False releases that acknowledgement. Repeating the current state returns the same `alarm` and version. A cleared alarm cannot change.

## ClearAlarm

Write · Access `operations` · Scope `tenant` · Retry `replay`

Supply `alarm_id`, `expected_version` and an optional `clear_reason`. Returns the cleared `alarm` and resolves its pages. Check the linked incident separately before resolving work.

## TriggerIncidentPage

Write · Access `staff` · Scope `tenant` · Retry `replay`

A page naming an alarm requires `operations` access and remains private. Pass `escalation_policy_id` and exactly one of `work_item_id` or `alarm_id`; `summary` is optional. Add `expected_policy_version` and `expected_team_version` to guard the target. The source must still be active. Returns `page` and sets `reused_active_page` when an existing page applies.

The same source and policy reuse a triggered or acknowledged page. A keyed retry returns its saved response. After exhaustion or resolution, a fresh request starts at the first step. Resolving an incident also ends its alarm pages, even if the alarm was linked to the incident after paging began.

## ListIncidentPages

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read visible `pages` with their delivery status, newest first. Set `only_mine` to the JSON boolean `true` to match the page's recorded responder, even after another person resolves it. Omit it or send `false` to include other responders. Acknowledgement and external delivery have separate states.

Filter by exact `team_id`, `work_item_id`, `alarm_id` or `escalation_policy_id`. Use the [same ID rules as the roster](coverage.md#listoncallschedules) and omit unused IDs. Supply `statuses` as an array of `TRIGGERED`, `ACKNOWLEDGED`, `EXHAUSTED` or `RESOLVED`. An empty array includes every status. The service applies all filters before counting and paging. Malformed IDs, wrong types and unknown statuses return 400 even when no pages are visible.

## AcknowledgeIncidentPage

Write · Access `staff` · Scope `tenant` · Retry `replay`

Pass `page_id` and `expected_version` to acknowledge a triggered page while its current step deadline is still in the future. An expired step rejects acknowledgement with 409; the next tick advances or exhausts it. Set `resolve` to true to resolve a triggered, acknowledged or exhausted page under the same permission and revision rules. An optional `note` is tokenized. The returned `page` has no pending escalation deadline.

## PreviewMaintenanceWindow

Read · Access `admin` · Scope `tenant` · Retry `read_only`

Supply a title, start and end, window kind and resource selection. For a scheduled edit include `maintenance_window_id` and `expected_version`. Read `review` for the pinned resource URIs, matching monitors and overlapping windows. Inspect the full counts alongside up to 32 examples in each list. Preview writes nothing. See [maintenance](../maintenance.md).

For targeted windows, `review.forecast` estimates simultaneous loss of the resolved URIs at `as_of` in the same snapshot. It includes every `unmapped` URI, the first 32 mapped `targets` and the first 32 dependent `deliveries` in ID order. `target_count` and `delivery_totals` cover all matches. Delivery totals report `count`, `changed`, `failed` and `uncertain`. A changed delivery can also be unavailable or uncertain. Use [ForecastServiceImpact](service-map.md#forecastserviceimpact) for the complete lists. This scenario is independent of the maintenance policy. A company freeze omits the estimate.

## UpsertMaintenanceWindow

Write · Access `admin` · Scope `tenant` · Retry `replay`

Return the previewed fields, `review_token` and `reviewed_at`. Set `confirm_tenant_wide` to true only for a company-wide change freeze. Use `SUPPRESS_ALARMS` or `CHANGE_FREEZE` and select up to 32 distinct resources through `affected_sid_uris` and `monitored_resources`. The same actor and role must confirm before the ten-minute review expires and no later than the start. Only scheduled windows can be edited. Returns `maintenance_window` with its pinned targets. The end instant is excluded.

## ListMaintenanceWindows

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Operators and administrators can filter by `monitor_id`, `site_id`, `maintenance_window_id`, title `search` and `view` of `SCHEDULE`, `HISTORY` or `ALL` (default). A site filter includes matching monitored resources and company-wide freezes. The result includes `windows`, `as_of`, `schedule_count` and `history_count`. Check `cancelled_at` before comparing the interval with current time.

## CancelMaintenanceWindow

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `maintenance_window_id`, `expected_version` and a required `reason` for a scheduled or active window. Give one line of up to 150 characters. Returns the updated `maintenance_window` with `cancellation_reason`, `cancelled_at` and `cancelled_by`. A closed window stays closed.

## AttachToMajorIncidentSwarm

Write · Access `staff` · Scope `tenant` · Retry `replay`

Provider staff supply `master_work_item_id` and `child_work_item_id` for distinct incidents. Only an owner can select a different `child_tenant_id`. Set `propagate_sanitized_updates` to opt in the child. Returns `membership_id`. To replace this link include its `expected_membership_id`.

## ListSwarmChildren

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Provider staff pass `master_work_item_id` for a page of `children` with membership IDs, propagation choices and lifecycle states. Only the owner receives cross-tenant members.

## BroadcastSwarmUpdate

Write · Access `staff` · Scope `tenant` · Retry `replay`

Provider staff supply `master_work_item_id` and a reviewed `sanitized_public_message_md`. The message goes to opted-in children as requester-visible text. Remove private details yourself. The handler rejects `@` but cannot guarantee redaction. Set `resolve_all_children` only to resolve eligible children too. Inspect `outcomes`, `operation_id` and `updated_child_ticket_count`.

## DetachFromMajorIncidentSwarm

Write · Access `staff` · Scope `tenant` · Retry `replay`

Provider staff supply `master_work_item_id`, `child_work_item_id` and the current `membership_id`. Include `child_tenant_id` for a cross-tenant child as owner. A stale membership fails. Both incidents remain.

## GetIncidentCommand

Read · Access `owner` · Scope `tenant` · Retry `read_only`

Pass `master_work_item_id` (ID or display key) and optional `page` for the newest decisions first. Returns `as_of`, `command`, `audiences`, `decisions` and `page` for one [major incident](../incident-command.md). Use the canonical `command.master_work_item_id` for writes. Before start, use each audience's `membership_id` to prepare the schedules. In progress, read the deadline independently of `delivery`, `last_delivery` and `escalations`. Each permitted destination has a scoped `preview_token` and `message`; an empty `previews` means no new send. Closed reports retain the service summaries instead. Reads do not advance the timer worker.

## UpdateIncidentCommand

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Pass `master_work_item_id`, `expected_version` (zero on start), `idempotency_key` and an `action` below. Include an internal `reason` of 1 to 150 visible-line characters except on `SEND`. Returns the master `id` and new command `version`. Reload for current permissions, previews and delivery receipts. The selected company and all linked companies must still admit the owner.

| Action | Fields and authority |
| --- | --- |
| `START` | The caller takes command. Set `technical_lead`, `communications_lead` and `schedules`: one `{membership_id, due_at, interval_minutes}` per child. Use UTC timestamps and 1 to 1,440 minutes. |
| `DECIDE` | Any current lead records a private decision. |
| `REQUEST` / `WITHDRAW` | Only the incident lead may request a different `incoming_lead` or withdraw the pending transfer. |
| `ACKNOWLEDGE` | Only that incoming actor can accept the current transfer. |
| `SEND` | The incident or communications lead submits `membership_id`, `route_id` and `preview_token` from one preview. No body, recipient URL or recovery override is accepted. |
| `CLOSE` | The incident lead supplies `prevention`, one to sixteen `{owner, task}` entries. No pending handover, pending send or unverified service permitted. |

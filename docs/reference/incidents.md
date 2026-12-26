# Alarms and incident response

[Command reference](../reference.md) · [Access and retries](../commands.md)

An alarm records a condition. A work item tracks the response, and a page requests a responder. Each has its own lifecycle. See [the on-call guide](../on-call.md), [recovery verification](../recovery.md) and [the incident scenarios](../acceptance.md).

Only provider operators, administrators and owners can read or manage raw alarms. Equipment alarms create provider-only technical incidents unless they correlate with existing work. Correlation keeps the existing audience for that work. A raw alarm and its responder page stay private. Site access does not grant alarm access. For customer communication see [service cases and notices](../assurance.md).

## IngestAlarm

Write · Access `ingest` · Scope `tenant` · Retry `replay`

Supply `perceived_severity` and either `dedup_fingerprint` or `external_alarm_id`. Include `affected_resource_uri` and `source_connector_binding_id` when available. A matching active fingerprint from the same source updates the alarm. A new unsuppressed alarm can create or reuse an incident. Inspect `alarm`, `deduplicated`, `suppressed_by_maintenance` and `correlated_work_item_id`.

## GetAlarm

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Pass `alarm_id` to read the current `alarm`, including its state and any linked work.

## ListAlarms

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Returns a page of `alarms`. Filter by `work_item_id`, `affected_resource_uri` or a `states` array containing `RAISED`, `UPDATED` or `CLEARED`. An empty array leaves the state unrestricted.

## AcknowledgeAlarm

Write · Access `operations` · Scope `tenant` · Retry `replay`

Pass `alarm_id`, `expected_version` and the boolean `acknowledged`. True records the first responder and time. False releases that acknowledgement. Repeating the current state returns the same `alarm` and version. A cleared alarm cannot change.

## ClearAlarm

Write · Access `operations` · Scope `tenant` · Retry `replay`

Supply `alarm_id`, `expected_version` and an optional `clear_reason`. Returns the cleared `alarm` and resolves its pages. Check the linked incident separately before resolving work.

## TriggerIncidentPage

Write · Access `staff` · Scope `tenant` · Retry `replay`

A page naming an alarm requires `operations` access and remains private. Pass `escalation_policy_id`, a `summary` and exactly one of `work_item_id` or `alarm_id`. Add `expected_policy_version` and `expected_team_version` to guard the target. The source must still be active. Returns `page` and sets `reused_active_page` when an existing page applies.

## ListIncidentPages

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read visible `pages` with their delivery status, newest first. Narrow the result with `team_id`, `work_item_id`, `alarm_id`, `escalation_policy_id`, `statuses` or `only_mine`. Acknowledgement and external delivery have separate states.

## AcknowledgeIncidentPage

Write · Access `staff` · Scope `tenant` · Retry `replay`

Pass `page_id` and `expected_version` to acknowledge a triggered page. Set `resolve` to true to resolve an open page instead. An optional `note` is tokenized. The returned `page` has no pending escalation deadline.

## UpsertMaintenanceWindow

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `title`, `starts_at`, `ends_at`, `window_kind` and `affected_sid_uris`. Choose `SUPPRESS_ALARMS` or `CHANGE_FREEZE`. Only a freeze can use `tenant_wide` instead of targets. To edit a future window add `maintenance_window_id` and `expected_version`. Returns `maintenance_window`. The end instant is excluded.

## ListMaintenanceWindows

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read a page of `windows`, including expired and cancelled records. Check `cancelled_at` before comparing the interval with current time.

## CancelMaintenanceWindow

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `maintenance_window_id` and `expected_version` for a scheduled or active window. Returns the updated `maintenance_window` with its cancellation time. A closed window stays closed.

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

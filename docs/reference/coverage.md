# Service hours and on-call response

[Command reference](../reference.md) · [Access and retries](../commands.md)

Use a business calendar for service time, an SLA policy for targets and an escalation policy for routing. See [service deadlines](../deadlines.md) and [on-call response](../on-call.md) for examples. Review the saved revision before changing or deleting a record.

To create a calendar, SLA policy, schedule or escalation policy, omit both its record ID and `expected_version`. To edit, copy the saved ID exactly into the field named below and send the current `version` as a JSON integer in `expected_version`.

Supplying only one field returns 400. IDs must be nonempty, single-line strings without control characters or surrounding whitespace, including nonbreaking spaces. A malformed ID returns 400 and an unknown ID returns 404. For an existing record, a quoted or zero version returns 400 and a stale version returns 409.

## UpsertBusinessCalendar

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply a unique `name` and `iana_timezone`. Use `UTC` or an available IANA name such as `Europe/Oslo`. The service trims surrounding ASCII whitespace from the zone before validation and storage. A blank or unavailable zone fails the write.

Add `weekly_windows_json` as encoded JSON with `days` (Monday 1 to Sunday 7), `start` and `end`, plus `holiday_iso_dates` for exceptions. Omit weekly windows on creation for all hours. To edit, add `calendar_id` and `expected_version`. Omit `iana_timezone` on an edit to keep the current zone. Returns `calendar`.

Renaming a calendar keeps active ticket timers and versions unchanged. The editor can fill in empty lists for implicit all-hours coverage, reformat weekly JSON, show a repeated weekday as one checkbox or trim whitespace around the zone. Changing the zone, working hours or holidays [updates affected tickets](../deadlines.md#count-working-time).

## ListBusinessCalendars

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read a page of `calendars` with working time, holidays, IDs and versions. The weekly windows are stored as JSON text.

## DeleteBusinessCalendar

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `calendar_id` and `expected_version`. A calendar referenced by an SLA policy cannot be removed.

## UpsertSlaPolicy

Write · Access `admin` · Scope `tenant` · Retry `replay`

Provide a unique `name` and `target_rules` with response or resolution targets in seconds. Optional `kind` and `priority` narrow a rule. Use `calendar_id`, `pause_on_states`, `valid_from`, `valid_until` and `escalation_policy_id` to configure time and notifications. To remove an end date, set `clear_valid_until` to true and omit `valid_until`. A default policy requires an unrestricted rule. To edit, add `sla_policy_id` and `expected_version`. Returns `sla_policy`.

## GetSlaPolicy

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Use `sla_policy_id` to read the current `sla_policy` before editing or assigning it.

## ListSlaPolicies

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read a page of `sla_policies`. Review validity dates and the `default_for_new_work` setting before choosing one. New work offers staff all active policies across the result pages.

## DeleteSlaPolicy

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `sla_policy_id` and `expected_version`. A reference from a work item prevents deletion.

## UpsertOnCallSchedule

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `team_id`, `name`, `iana_timezone` and nonempty `layers` on creation and on every edit. The service trims surrounding ASCII whitespace from the zone and saves the validated name. Use the original request, including the zone spelling, for a [retry](../commands.md#retry-a-command).

Each layer lists ordered `participant_pseudonym_ids`. It can specify `effective_from`, `rotation_interval_hours` (default 168) and `handoff_hour_local` (default 0). Provide `schedule_id` and `expected_version` on edits. Returns `schedule`. Changing teams requires a new schedule.

## ListOnCallSchedules

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Read all `schedules` or supply an exact `team_id`. Use the selected schedule's version for each override change.

When listing schedules, overrides, responders or escalation policies, omit an ID filter to leave it unrestricted. Supply a nonempty ID on one line, without control characters or surrounding whitespace. This includes nonbreaking spaces. Malformed IDs return 400 even on an empty list. A valid ID with no match returns an empty list.

## CreateOnCallOverride

Write · Access `admin` · Scope `tenant` · Retry `replay`

Choose `schedule_id` and `responder_pseudonym_id`. Supply `expected_schedule_version`, `starts_at` and `ends_at` with an optional `reason`. Returns `override` and the new `schedule_version`. The service trims the schedule and responder IDs before storing them. The cover interval includes its start and excludes its end.

## ListOnCallOverrides

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply an [exact `schedule_id`](#listoncallschedules) to read `overrides` for one schedule. Omit it to read overrides across all schedules. Use `ResolveCurrentOnCall` to check which override applies.

## DeleteOnCallOverride

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `override_id` and `expected_schedule_version`. Removes the exception and returns the new `schedule_version`.

## ResolveCurrentOnCall

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Returns `responders` for matching schedules at `at_time` or now. Supply `team_id`, `schedule_id` or both as [exact IDs](#listoncallschedules). When both are present, the schedule must belong to that team. Inspect primary, secondary, active override and next handoff fields. Previewing another time never dispatches a page.

For a whole-day rotation, the first listed participant takes the shift beginning at the local handoff on the layer's start date. If `effective_from` precedes that handoff, the last participant covers the opening interval. The layer contributes no responder before `effective_from`. Check `shift_ends_at` for the next boundary across layers and overrides. [Coverage rules](../on-call.md#define-coverage) explain skipped and repeated hours, availability and temporary cover.

## DeleteOnCallSchedule

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `schedule_id` and `expected_version`. Remove overrides and references from escalation policies first. An active page's pinned policy can still prevent deletion.

## UpsertEscalationPolicy

Write · Access `admin` · Scope `tenant` · Retry `replay`

Supply `team_id`, a unique team-local `name` and 1–100 ordered `steps` with `target_kind` and an applicable `target_id`. The first `delay_seconds` must be zero. Later delays range from 1 to 86,400 seconds. Include `policy_id` and `expected_version` on edits. Returns `policy`. Active pages keep their pinned revision.

## ListEscalationPolicies

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Returns all `policies` or those matching an [exact `team_id`](#listoncallschedules). Pass the selected policy ID as `escalation_policy_id` when triggering a page.

## DeleteEscalationPolicy

Write · Access `admin` · Scope `tenant` · Retry `replay`

Pass `policy_id` and `expected_version`. An active page or an SLA policy using this destination prevents deletion.

# Service deadlines

An SLA policy sets the time a team has to respond and resolve an item. Its calendar says which seconds count. A hold can stop the clock. A [page](on-call.md) calls the on-call responder when the remaining budget becomes urgent.

## Start with one incident

Use a fresh `acme` tenant from the [private setup](../README.md#try-a-private-local-database), stopping after `CreateTenant`. Run these commands in order.

```sh
./openmsp call UpsertSlaPolicy '{"tenant_id":"acme","name":"Service desk","default_for_new_work":true,"target_rules":[{"resolution_target_secs":28800},{"kind":"TROUBLE_TICKET","priority":1,"response_target_secs":900,"resolution_target_secs":3600}]}'
./openmsp call CreateWorkItem '{"tenant_id":"acme","kind":"TROUBLE_TICKET","priority":1,"title":"VPN unavailable"}'
./openmsp call TransitionWorkItem '{"tenant_id":"acme","work_item_id":"INC-1","expected_version":1,"target_lifecycle_state":"HELD"}'
./openmsp call TransitionWorkItem '{"tenant_id":"acme","work_item_id":"INC-1","expected_version":2,"target_lifecycle_state":"IN_PROGRESS"}'
./openmsp call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"INC-1"}'
```

Creation starts a 15-minute response target and an hour for resolution. Both clocks pause on hold. Starting work completes the response and resumes the remaining resolution time. Inspect `work_item.sla_timers` and the projected breach timestamp. Run a [timers worker](worker.md) to record crossings during quiet periods.

## Set the service agreement

- Use `UpsertSlaPolicy` with a tenant-unique name. Include `sla_policy_id` and `expected_version` to edit. `valid_from` is inclusive and defaults to creation; an explicit RFC 3339 epoch start is preserved. `valid_until` is exclusive. Fractional or offset bounds floor to the earlier whole UTC second before validation and storage; bounds that collapse to the same second fail as an invalid interval. Expiry prevents new assignments. Existing clocks continue.
- Every rule requires a positive `response_target_secs` or `resolution_target_secs`, each at most 31,536,000. Use the [work kind](work.md) and priority 1 to 5 to narrow a rule. A missing kind or priority matches any. Priority zero also matches any. The order of preference is both selectors, kind, priority, unrestricted. An explicit assignment with no matching rule fails on creation or when switching policy.
- Opt into `default_for_new_work` to supply targets on new tickets without an explicit policy. Include an unrestricted rule. Only one default may cover an instant. Requesters inherit it. Staff can explicitly submit an empty `sla_policy_id` to leave new work untimed.
- The default pause states are `HELD`, `PENDING`, `WAITING_CUSTOMER`, `AWAITING_CLIENT_INFO` and `AWAITING_CLIENT_SIGN_OFF`. An explicit `pause_on_states` replaces that list. An empty array keeps time running on holds. Terminal states close active clocks. Reopening resumes the remaining resolution budget.
- The first assignment fixes the target durations. Later priority, target or policy changes cannot erase elapsed time or a breach. A different `sla_policy_id` changes future coverage, pauses and routing. Clearing an active assignment keeps the original targets on an all-hours clock with the default pauses.
- Stored timer targets remain within the 1 to 31,536,000-second bound. An authenticated but inconsistent imported timer or policy rule with no positive target or a target outside that bound rejects seeding or assignment, including switching an already-timed item, with `409` and leaves persisted state unchanged. Public policy input rejects the same rule shapes with `400`. Timer arithmetic that would exceed the unsigned range rejects the transaction with `409` and leaves persisted state unchanged. Completed timers remain a no-op.

## Count working time

Use an exact, single-line ID and the current numeric revision to edit a calendar, SLA policy, rotation or escalation policy. Reordering holiday dates, windows or weekdays, repeating a weekday or reformatting the JSON does not change ticket revisions. Splitting or overlapping windows also preserves ticket revisions if the covered seconds on each weekday stay the same. Changing the time zone or introducing a gap still requires a handoff.

Omit a calendar for continuous coverage. To restrict coverage, create a calendar with `UpsertBusinessCalendar` and use the returned `calendar.id` as the policy's `calendar_id`. This example uses local weekdays in Oslo.

```json
{
  "tenant_id": "acme",
  "name": "Oslo weekdays",
  "iana_timezone": "Europe/Oslo",
  "weekly_windows_json": "[{\"days\":[1,2,3,4,5],\"start\":\"08:00\",\"end\":\"16:00\"}]",
  "holiday_iso_dates": ["2027-01-01", "2027-05-17"]
}
```

Monday is 1 and Sunday is 7. Windows include the start and exclude the end. Use `24:00` only for an end. Overnight shifts continue into the next local day. Overlaps count once. A holiday suppresses its local date, including any portion after midnight. A repeated hour counts twice and a skipped hour contributes zero. An empty window array covers all hours outside holidays. The host supplies IANA time zone data. The forecast looks ahead ten years. A missing projection can mean a pause, completion or insufficient scheduled time within that horizon.

A calendar or pause edit closes running intervals using the previous schedule before projecting under the new one. Affected open work changes revision in the same transaction. Refresh forms with stale versions. The operation scans affected tenant work, so large edits can hold the writer. Keep host clocks accurate. Backward adjustments cannot move a saved timer cursor backward. Service-clock, calendar and schedule boundaries use whole UTC seconds: RFC 3339 fractional seconds and equivalent offsets are reduced to the earlier whole second before storage and comparison, and timer cursors use the same rule after a restart. Commands that require exact whole seconds reject a non-zero fraction before conversion.

## Escalate a missed target

At 75%, 90% and 100% the thresholds are `warning`, `urgent` and `breached`. A late poll records only the highest newly crossed threshold per metric. Holds defer warnings until work resumes. They cannot undo a breach. Completion records the highest newly crossed threshold in internal history without paging a finished target; starting work completes only the response target, records its crossing and keeps the resolution clock running. An earlier poll's crossing is never duplicated. The timeline keeps one internal entry for each active crossing. Requesters cannot see these entries.

Use `escalation_policy_id` to select a destination on the SLA policy. Otherwise the alphabetically first opted-in policy on the assigned team receives the page. Enable this with `trigger_on_sla_warning` on the team's escalation policy. Unassigned work needs an explicit destination. `page_at` defaults to `urgent`. The highest simultaneous threshold supplies a single page. Existing triggered or acknowledged pages for the same work and policy are reused.

[`Tick`](reference/workspace.md#tick) includes scheduled page actions, changed work and service impact revisions in `changes`. It reports `deadline_events` for crossings and `journal_changes` for all associated writes, including queued hub deliveries. A page counts once even if it produces both a notification and an external delivery. A staff edit can also publish a crossing. Reading an item or generating usage computes current elapsed time without consuming an alert. [Monthly usage](usage.md#explain-a-month-end-breach) assigns excess seconds to the UTC month in which they elapsed.

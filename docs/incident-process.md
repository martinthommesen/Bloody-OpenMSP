# Find delays in incident resolution

In a company’s **Work queue**, choose **Incident delays**. The initial period is the last seven days. Set **From** and **Until** in UTC, then choose **Show paths**. To compare periods, fill in both comparison dates. **Current team** and **Incident key or ID** apply to both periods. A team filter selects incidents assigned to that team **now**; it does not discard time spent with earlier teams.

Expand a path to see where the time went. Follow a linked event to the exact activity entry, even if newer notes have pushed it off the first page. **All activity** opens the current timeline. **Incident delays** in the breadcrumb returns to the same company, periods and filters.

An approval can be pending in the selected period but expired when you follow its link. The ticket, selected source and access checks use [one snapshot](adr/0009-ticket-read-snapshot.md) at the ticket’s **Updated** time. Refreshing checks access again. An approval or activity entry from another ticket cannot be shown on this one.

The [read command](reference/workspace.md#getincidentprocessview) accepts [Unix seconds and RFC 3339 timestamps](reference/timestamps.md). Each period includes its start and excludes its end. Fractional timestamps round down to a whole second. The maximum span is 365 days. `observed_until` is the earlier of the requested end and the read time. A future period has no observations.

```sh
./openmsp call GetIncidentProcessView '{"tenant_id":"acme","window_from":"2026-11-02T08:50:00Z","window_to":"2026-11-02T09:10:00Z","compare_from":"2026-10-26T08:50:00Z","compare_to":"2026-10-26T09:10:00Z","work_item_id":"INC-1"}'
```

## Reconcile a twenty-minute path

The fixture uses a Monday calendar open from 08:00 to 09:00 UTC. An incident starts at 08:50. Its policy pauses on `WAITING_CUSTOMER`. At 09:05 the team starts work again, completing the first response. The incident is still open at 09:10.

| UTC interval | Work state | Service calendar | Count once as | First response / resolution |
| --- | --- | --- | --- | --- |
| 08:50–08:55 | Open | In hours | 5 min active | 5 min / 5 min |
| 08:55–09:00 | Waiting for customer | In hours | 5 min customer wait | Paused / paused |
| 09:00–09:05 | Waiting for customer | Outside hours | 5 min customer wait | Paused / paused |
| 09:05–09:10 | In progress | Outside hours | 5 min excluded | Complete / 0 min |

**5 active + 10 waiting + 5 excluded = 20 minutes.** The ten-minute wait contains five minutes outside service hours. In the interval evidence, the wait runs 08:55–09:05, its single in-hours span ends at 09:00 and `outside_calendar_seconds` is 300. Those 300 seconds are already in `customer_wait_seconds`. Do not add them to the excluded bucket or add the clock totals to the wall time.

## Read totals and evidence

The summary covers all matching visible incidents, not only the ten longest paths shown. Paths sort by observed seconds descending, then stable work ID. Totals are incident-seconds, so two overlapping incidents can produce more time than the period length. Compare periods of similar length and check the incident counts. A request matching over 256 candidate incidents in either period returns 409 rather than sampling. Narrow the period or select a team or incident.

Each `durations` object reconciles `observed_seconds` to the sum of:

- `active_seconds`: running work inside service hours, not a measurement of an individual’s effort.
- `waiting_team_seconds`: held, pending, vendor or change waits and other non-customer states that pause a live clock.
- `customer_wait_seconds`: waiting for a customer, client information or client sign-off.
- `calendar_excluded_seconds`: only off-hours seconds **outside** waits.
- `unclassified_seconds`: time that cannot be assigned reliably.

`terminal_seconds` is separate. A resolution ends the active interval. Reopening resumes the remaining resolution obligation, not a completed response clock. Status and handoff events in the same second apply in posting order and add no intervening seconds. A period ending at a transition reports the preceding state.

**Service clocks.** The `clocks` totals use the local [SLA policy and calendar](deadlines.md), not separate [customer or supplier agreements](work-deadlines.md). A wait still counts as a wait when the policy does not pause it. An untimed incident has no clock pause. `paused_seconds` counts a pause once, even if two obligations pause together. `wait_outside_calendar_seconds` records the overlap. The period’s first-response charge stops at the stored completion instant. A policy handoff uses the previous calendar up to the change and the new hours and pauses afterwards. The `targets` on each path are the original obligations, not the latest policy defaults or new budgets for each period. The report uses current names for teams, policies and calendars.

If wall time moves backwards, a status change can appear before the timer's stored completion. The report splits the interval at completion and applies the service calendar to each part. For example, on an all-hours ticket a title edit at 100 seconds can advance the clock before an operator starts work at a recorded 90 seconds. At 150 seconds the report counts 100 seconds for first response and 150 for resolution.

The work state and team change at the recorded event. For a timed incident, `service_clock_at` records when each status or handoff takes effect on the service clock. **Source events** shows this time when it differs from the recorded time. The clock keeps the earlier pause and calendar until then, even across several changes or a policy switch.

Suppose a customer wait started at 30 seconds in that example. The operator moves the ticket back to Open at 85 seconds, then to In Progress at 90. The customer wait ends at 85 seconds. Both changes take effect on the service clock at 100 seconds, so it stays paused for another 15 seconds. The report counts 30 seconds for response and 80 for resolution. A carried pause uses `pause_entry_id` for its earlier evidence, or an empty ID for a pause at creation. If a schedule edit erased the earlier rule and the timer cannot establish what happened, the overlap stays unclassified with `clock_transition`. Missing or inconsistent service timestamps leave the history unclassified. The report checks each observed change, even if its service time falls after the period. A resolution that disagrees with a settled timer leaves the affected ticket visible with unclassified time. When a pause carries over from an earlier status, follow **Pause started** to see the original activity if you have access.

If the operator instead resolves the ticket at 90 seconds, the report counts terminal time from 90 seconds. The earlier service clock still applies through 100 seconds. A comparison covering only those ten seconds includes the ticket even though its observed work time is zero.

A policy or calendar edit at 80 seconds cannot change a clock already settled through 100 seconds. When the earlier rule is unavailable, this ticket shows uncertain service time until settlement. This applies even after resolution or a transfer to a different policy. The report checks each ticket and schedule separately, so other tickets can use the new rule immediately. Recording the settlement leaves the closed or transferred ticket unchanged.

`sla_threshold` links are recorded clock events, not conclusions drawn from a long elapsed time. For the [missed-poll example](https://github.com/martinthommesen/Bloody-OpenMSP/issues/604), a 100-second response target starting at 09:58:20 completes at 10:00:01. With or without a poll immediately before completion, the history contains one breach at 101 active seconds with a 10:00:00 due time. Only the poll while still running can page. A later poll cannot page the completed target.

**Patterns.** At least two transfers between the same unordered pair of teams, a continuous clock pause of at least one hour in the period, or a pause entered without a recorded status reason merit review. Reassignment does not reset a continuous pause. Follow the linked transfers or status changes; a policy change can also introduce a pause. If a clock was paused at creation, the incident is the source. Each observation is `unusual_pattern`, with `policy_violation: false`. Counts are by affected incident. Approval waits run from request to decision or expiry, clipped to the period. They can overlap the work states and are not added again.

**Scope and gaps.** Both periods apply current company and work visibility. Staff can inspect only evidence permitted by its own audience; requesters cannot open this view. Hidden incidents do not count. A missing or restricted lifecycle chain can leave the end state unknown (`open_at_end: null`), never counted as known open. The report includes source IDs, not note bodies, review reasons or approval payloads. Links recheck access against current records.

`history_complete: false` flags a `partial` or `unclassified` history. Check `incomplete_reasons` before comparing. Missing clocks and broken event chains are not reconstructed from today's state. For each incident the read retains up to 256 relevant timeline entries, including earlier transitions needed to establish the initial state, and 128 overlapping approvals. Truncation is explicit. A missing approval clock omits that wait, not the known work history.

Locally opened incidents record `handoffs_from_creation`. Without that marker, the current assignment cannot establish which team or policy applied at creation. The report marks earlier coverage `assignment_history_unavailable`, omits the interval's team and schedule and leaves nonterminal seconds unclassified until the first captured handoff. A later period can use that handoff without inventing earlier assignments.

An accepted timing change stamps `timing_since` on the policy or calendar. If a current record lacks this field, its last saved update establishes the earliest time the report can use that revision. A name edit or target-only change preserves a valid starting time unless the save predates it. The later of the policy and calendar times applies. For example, if the policy is known from 08:30 and the calendar from 08:45, a period starting at 08:40 has five unclassified minutes.

Missing or inconsistent revision timestamps and damaged timing markers leave the schedule unavailable. A later save can establish a new baseline only from the save time and only if the saved revision is valid. Renaming a schedule cannot fill gaps in earlier history. For example, suppose a ticket has been settled through 08:10. After a clock correction the owner renames the calendar at 08:08 and again at 08:09. The old ticket keeps its uncertain interval through 08:10. A new ticket opened at 08:09 can use the saved schedule immediately. Neither rename restarts a timer or sends a page. The report cannot recover unrecorded reassignments or prove an older calendar configuration. Reading it does not update work, run a timer, record a threshold or change an archived journal.

## Verify the implementation

Use the [repository toolchain](development.md#build-and-test) and synthetic fixtures:

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/incidents/delays.blood tests/incidents/delay_history.blood tests/state/incidents/delays.blood tests/workspace/incident_delays.blood tests/sla/clock_history.blood tests/state/clock_history.blood --engine native
```

The [finite model](../tests/state/incidents/delays.blood) calls the production command. Six histories (calendar boundary, coincident reopen, transfers, private hold, missing status clock and expired approval) cross three viewers (admin, client and requester), three windows (full, tail and inverted), comparison on/off and current-team filtering on/off. Four actions cycle the dimensions. The test requires `Proved`, 216 states and 864 transitions, independent expected durations and dispositions, and unchanged company and directory partitions.

The [clock](../tests/incidents/delays.blood) and [history](../tests/incidents/delay_history.blood) scenarios check accepted and refused edits, actual service timers, incomplete evidence, reload and ranking. The [workspace test](../tests/workspace/incident_delays.blood) follows the same transfer as a provider owner and company client, then verifies that only the owner can open a private event on shared work. The proof does not cover every possible timeline, concurrent writers, external responders, the correctness of host time-zone data or whether a pattern caused the delay.

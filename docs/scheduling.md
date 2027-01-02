# Schedule coverage and business time

Open **On call** in the selected organization. Operators and client staff can preview coverage, send pages and respond to open pages. Administrators and owners can also edit schedules, escalation policies, business calendars and SLA policies. Requesters and auditors cannot open this workspace.

## Try it with synthetic data

Start the [demo workspace](workspace.md). Use **Alex Kim**. No external responder is contacted.

1. Open **On call** and review **Network support**. Under **Rotations**, choose **Add override**. Pick **Alex Kim** or enter another responder ID, set a reason and keep the proposed hour of coverage. Select **Save override**.
2. Return to **Incident pages**. Confirm that the primary responder shows temporary cover. Use **Preview** to inspect a future time after the end, then select **Now**. Under **Rotations**, remove the override and confirm removal.
3. Under **Escalations**, create an escalation policy for **Network operations**. Enter a new name and choose **Network support** as the first destination. Select **Add step**, choose **Named responder**, enter **Maya Chen** and leave a five-minute wait. Save the policy.
4. Under **Incident pages**, select **Send page**. Use the new policy, pick one open item and enter a synthetic summary. Send it, acknowledge the resulting page and resolve it. The demo has no timers worker. Use the [worker](worker.md) on a configured store to process unattended timeouts.
5. Under **Calendars**, create **Support hours** with UTC weekdays from 09:00 to 17:00. Enter one holiday per line. Save and reopen the calendar to check the selected weekdays.
6. Under **SLA policies**, create **Support targets**. Select **Support hours**, choose a 30-minute first response and a four-hour resolution, then save. Go to **Work queue**, select **New work** and choose this policy for a test incident. Open the saved item to review its deadline.

**New work** offers every currently active SLA policy to staff, including policies after the first page of 500. Choose **No target** to leave the policy unassigned. Requesters keep the tenant defaults. The work command checks the policy again at submission.

## Understand the controls

| Area | Behavior |
| --- | --- |
| Time zone | Rotations and calendars accept `UTC` or an available IANA name such as `Europe/Oslo`. Saving removes surrounding ASCII whitespace from the zone before validation, including workspace forms, and stores the validated name. Existing stored padded names still load for clock calculations without rewriting the records. Publishing an agreement snapshots the trimmed calendar zone. |
| Rotation | Enter one responder ID per line in shift order. Additional layers provide parallel coverage. Handoff hours use the rotation's IANA zone. Daily boundaries follow local clock changes. One-off date and time fields use UTC. |
| Override | An override starts at the selected instant and excludes the end. The latest applicable entry wins. The schedule revision changes on addition or removal. |
| Escalation | The first remaining step runs immediately. Later steps wait up to a day. Choose a named responder, the team lead or a rotation on the same team. Active pages pin the policy they used. |
| Page | Pick one open item or active alert. Enter a work item key for an item outside the first 500 options. The command checks the selected team and policy revisions. Previewing another time never changes dispatch time. |
| Calendar | Select weekdays per window. Earlier closing times cross midnight. Overlaps count only once. Selecting all hours clears the weekly windows while preserving holidays. |
| SLA | Enter exact targets in seconds, minutes, hours or days. Zero omits one target. Choose paused work states, optional validity bounds and a paging threshold. Defaults need an unrestricted rule. More specific rules win by work type, then priority. |

**Add** on a repeating row previews the expanded form. Only **Save** commits the whole edit. Mark unwanted rows for removal and save. The editor supports up to 100 rows and a 256 KiB request. Larger rotations require the command API. The command validates duplicates, inactive responders, invalid windows and in-use deletions. Reload after a stale revision and reapply the change.

Policy, calendar, schedule and override commands validate allowed fields and references before saving. Supplied record IDs and all delete identifiers must be exact. On override creation, `schedule_id` and `responder_pseudonym_id` are references: surrounding whitespace is trimmed and the normalized values are stored, so padded references remain accepted and linked to the same record. Omitting an optional value keeps the saved setting; an invalid edit or stale revision leaves the active configuration unchanged.

Schedule, override and timer boundaries use whole UTC seconds. RFC 3339 fractional seconds and equivalent offsets are reduced to the earlier whole second before storage and comparison, so a reload chooses the same shift and elapsed interval. A skipped local handoff shifts forward by the gap using the pre-gap offset: `Antarctica/Troll` local 02:00 on 2026-03-29 becomes 04:00 local, or 02:00Z. A repeated local handoff keeps the first occurrence. Store the normalized UTC instant rather than the original spelling.

## Recover an unreadable time zone

A stored calendar or rotation with a blank or unavailable `iana_timezone` stops zone loading before every normal company command, including list commands, ordinary single-entity reads such as `GetAlarm`, writes and deletion. A single-entity detail lookup that uses the direct detail path can still return its record without loading zones. OpenMSP does not rewrite or discard the record. Stop writers and workers, preserve the original store, key and executable, and record its checkpoint as described in [Check a restored database](store-recovery.md#record-a-checkpoint). `verify-store` checks the store but does not repair the zone. Restore a verified backup whose stored zones load, or choose an unused path for a [fresh store](store-formats.md#choose-the-right-store-for-a-build) and re-enter configuration there. Never initialize over the unreadable file or replace it silently at the same path. Historical agreement snapshots with an unavailable zone stop that clock only; withdrawal remains available.

## Verify or extend

Start with [page routing](../workspace/render/page.blood). The [submission handler](../workspace/scheduling/submit.blood) selects the input fields, command and return tab together. Adding a row keeps the edit in memory until the user saves the form. The command handlers own authorization, validation, version checks and persistence.

The [editor](../workspace/components/scheduling/editor.blood) and [defaults](../workspace/components/scheduling/defaults.blood) restore the saved revision and row count. Each form keeps its display renderer and submission model together. For a field change, edit both directions in [rotations](../workspace/components/scheduling/rotation.blood) and [rotation model](../workspace/components/scheduling/rotation_model.blood), [escalations](../workspace/components/scheduling/escalation.blood) and [escalation model](../workspace/components/scheduling/escalation_model.blood), [calendars](../workspace/components/scheduling/calendar.blood) and [calendar model](../workspace/components/scheduling/calendar_model.blood), or [SLA targets](../workspace/components/scheduling/target.blood) and [target model](../workspace/components/scheduling/target_model.blood). The [row model](../tests/state/scheduling_rows.blood) checks order, exact durations and rejected edits.

The [on-call guide](on-call.md) describes dispatch and the [deadline guide](deadlines.md) explains clock behavior. For an API edit, omitting `valid_until` keeps the current end. Set `clear_valid_until` to true to remove it. Combining both fields fails validation.

Run `blood test tests/workspace/scheduling.blood tests/workspace/scheduling_limits.blood tests/workspace/policy_selection.blood tests/state/policy_selection.blood tests/state/coverage.blood tests/state/scheduling.blood tests/state/scheduling_rows.blood --engine native`. See the [proof bounds](verification.md). The HTTP scenarios use Blood's simulated clock and filesystem with real application routing and storage transactions.

# On-call response

A page asks a responder to take ownership. An escalation policy sets the sequence of responders and how long each has to acknowledge. A schedule resolves a responder for the current time. The worker records missed deadlines and delivers approved notifications.

## Try an incident

Start with a private `acme` tenant from the [setup guide](../README.md#try-a-private-local-database), stopping after `CreateTenant`. The shell example uses `jq` to copy returned IDs. The responder is synthetic.

```sh
team=$(./openmsp call UpsertTeam '{"tenant_id":"acme","slug":"desk","display_name":"Service desk"}' | jq -r .team.id)
./openmsp call UpsertEscalationPolicy "{\"tenant_id\":\"acme\",\"team_id\":\"$team\",\"name\":\"Urgent\",\"auto_trigger_max_priority\":2,\"steps\":[{\"target_kind\":\"subject\",\"target_id\":\"lee\"}]}"
./openmsp call CreateWorkItem "{\"tenant_id\":\"acme\",\"title\":\"VPN unavailable\",\"kind\":\"TROUBLE_TICKET\",\"priority\":1,\"assigned_team_id\":\"$team\"}"
incident=$(./openmsp call ListIncidentPages '{"tenant_id":"acme","statuses":["TRIGGERED"]}' | jq -r '.pages[0].id')
./openmsp call AcknowledgeIncidentPage "{\"tenant_id\":\"acme\",\"page_id\":\"$incident\",\"expected_version\":1}"
./openmsp call TransitionWorkItem '{"tenant_id":"acme","work_item_id":"INC-1","expected_version":1,"target_lifecycle_state":"RESOLVED","status_change_reason":"VPN restored"}'
./openmsp call ListIncidentPages '{"tenant_id":"acme","statuses":["RESOLVED"]}'
```

The first page goes to `lee`. The acknowledgement stops escalation. Resolving the incident ends the page. The final row has version 3 and delivery status `INTERNAL_ONLY`. No external service is needed.

In the workspace, open **On call** to check coverage, delivery status and available actions. Under **Incident pages**, **Page target** identifies the responder selected by the escalation policy. The desk puts responder IDs in quotation marks so you can see spaces at either end. **Unassigned** without quotation marks means the policy found no responder.

Another staff member can acknowledge the page. Look for **Acknowledged by** and the UTC time to see who took the page and when. This [handoff](verification/service-desk.md#investigate-incidents-and-page-responders) stays visible after resolution. A page resolved without acknowledgement has no such entry.

## Choose what wakes someone up

- Use `auto_trigger_max_priority` from 1 through 5 for new, reopened, reassigned or newly urgent incidents on the policy's team. Zero or omitted disables priority paging. Lower numbers are more urgent. Explicitly set `include_unassigned` for unassigned incidents. Among eligible policies the first name in byte order wins, then the first ID.
- A critical alarm counts as priority 1 and a major alarm as 2. Suppression windows prevent paging. A subsequent unsuppressed observation can make an existing alarm actionable. Repeated observations at the same severity reuse the active correlation. Clearing an alarm ends its pages. Resolving the correlated incident also ends its alarm page, including when maintenance delayed the alarm's work link. Only provider operations staff can see those pages. They stay in the on-call workspace, even when an alarm correlates with a shared ticket.
- A [service deadline](deadlines.md) can point directly to a policy or choose an assigned team's policy with `trigger_on_sla_warning`. A manual `TriggerIncidentPage` takes one work item or one alarm plus `escalation_policy_id`. A page naming an alarm requires provider operations access.
- While a page is triggered or acknowledged, a request with the same source and policy returns that active page with `reused_active_page`, preserving its acknowledgement and recorded responder without adding a notification or delivery. Work display keys resolve to the stored work ID. An alarm keeps its own identity even if maintenance delayed its link to a ticket. Paging the ticket directly creates a separate page. Use `only_mine` on `ListIncidentPages` for your current assignments. Use the latest `expected_version` for acknowledgements or explicit resolution with `resolve` set to true. A triggered page accepts acknowledgement only before its current step deadline; at or after the deadline the step is expired and a tick advances or exhausts it. Use explicit resolution to end a triggered, acknowledged or exhausted page. A retry with the same `idempotency_key` replays the saved response without duplicating notifications. After the page is exhausted or resolved, an unkeyed request for the same source is a new page request: it creates a fresh page at the first step and adds a new notification.

## Define coverage

Use `UpsertOnCallSchedule` with `team_id`, `name`, `iana_timezone` and one or more `layers`. Use `UTC` or an available IANA name such as `Europe/Oslo`. The service trims surrounding ASCII whitespace from the zone before validation and returns the saved zone name. A blank or unavailable zone fails the write without changing the schedule. Use the original request, including the zone spelling, for a retry. Each layer has `participant_pseudonym_ids`, `rotation_interval_hours`, `handoff_hour_local` and optional `effective_from`. Omit the interval for a 168-hour week, or provide 1–8760 whole hours. The local handoff hour is 0–23. Whole-day intervals follow local dates. A repeated handoff hour transfers duty on its first occurrence. During a gap the transfer moves forward by the offset change. Other intervals count elapsed hours. Use `ResolveCurrentOnCall` to inspect a schedule, optionally at `at_time`. If a stored schedule or calendar zone is blank or unavailable, every normal company command, including list commands, ordinary single-entity reads such as `GetAlarm`, writes and deletion, fails until an operator follows [recover an unreadable time zone](scheduling.md#recover-an-unreadable-time-zone); only a direct single-entity detail lookup can still return the record.

Create temporary cover with [CreateOnCallOverride](reference/coverage.md#createoncalloverride), supplying the required schedule, version, responder and interval fields and an optional reason. Filter `ListOnCallOverrides` by the stable schedule ID. The override includes its start and excludes its end. Remove even expired entries with `DeleteOnCallOverride` and the latest `expected_schedule_version` before retiring a schedule. An inactive or withdrawn directory user stays unavailable until active again. A manually named responder can cover the shift.

An escalation step has `target_kind` equal to `subject`, `schedule` or `team_lead`. Supply the subject or schedule ID as `target_id`. Leads come from the policy team. The first delay is zero and later `delay_seconds` values are 1–86400. After the last step, `final_step_timeout_seconds` defaults to 300. `repeat_cycles` adds up to 100 repetitions. Each active page pins its policy revision. Every step resolves current coverage again. Editing a policy cannot orphan a schedule used by a live page. Use a [timers worker](worker.md) to advance timeouts.

To check a first handoff, use a daily or weekly UTC layer with responders `a` and `b` in that order. Set `effective_from` to `2026-10-24T05:00:00Z` and `handoff_hour_local` to 7. With both responders available and no overrides, a 06:00 preview shows `b` on duty until 07:00. At 07:00, `a` takes over for the full day or week. A schedule step that pages `b` and repeats at 07:00 will page `a` on that repeat. The handoff alone sends no page.

## Send a page outside the workspace

1. On an ordinary team, set `paging_webhook` to an exact HTTPS endpoint. The complete URL must fit in 2,048 UTF-8 bytes, including `https://`, hostname, optional port and path. Optionally set `paging_webhook_secret_ref_uri` and `paging_delivery_policy` with the [event delivery limits](worker.md#event-contract). Use a tenant-scoped reference. Supply it again when changing the URL. Omitting the reference on a new URL uses mutual TLS alone.
2. Approve the returned `team.paging_subscription_id` as an **event** destination, version 1, in the [worker profile](worker.md#approve-a-destination). Pin its address, certificate identity and path. Only a deployment operator can authorize an actual connection.
3. The receiver verifies the event headers and handles a CloudEvents 1.0 JSON envelope. Types follow `io.openmsp.oncall.page.<event>.v1` for triggered, escalated, acknowledged, resolved and exhausted. Data includes the team, page, work reference, responder, cycle, step, status and page revision. Summaries, user comments, credential references and pinned policies stay local. Alarm pages and provider-internal work never authorize a new page delivery. If a dedicated provider receiver needs raw events, see the [TMF642 subscription requirements](integrations.md).
4. Deduplicate by delivery ID and keep the highest revision per tenant and page. Discard older revisions even if they arrive later. A newer transition cancels superseded attempts. An external call already sent cannot be recalled. A late report cannot mark a newer event delivered.

If validation fails, the team, its subscription and pending notifications stay unchanged. Correct the URL and submit the same `expected_version` and `idempotency_key`. A successful change of URL, reference or delivery policy retires the old queue. Update the worker with the new subscription ID. Clearing the URL disables external paging. A failed attempt retries under the subscription's limit. Inspect `ListWebhookDeliveries` for attempt counts and use `ReplayDeadLetterDeliveries` only after correcting the destination. Stale pages, expired steps and unavailable responders cannot acquire a new lease. The page revision is unaffected by delivery attempts.

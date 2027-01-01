# Review an incident draft without sending it

Use [Investigate incident](analysis.md) as usual. If the company separately enables
`incident_recovery`, an operations responder can also ask for a staff brief and
an editable customer reply. This is a **deterministic offline simulation** on
synthetic tickets, not inference. It makes no network requests and runs no checks.
Before opting in, [check every reader and recovery build](model-policy.md#check-every-reader-before-opting-in).

**Keep the whole result with staff.** Read `staff_brief.findings.work` and the
`observations` beside it. Each finding identifies either the ticket and revision
or a timeline entry, revision, time, audience and reported result. Compare them
with [GetWorkItem](reference/workspace.md#getworkitem) and
[ListTimelineEntries](reference/workspace.md#listtimelineentries). A conflict
means the reports disagree. Missing or consistent reports do not prove recovery
either. The hypothesis is not a finding. The suggested check is not a diagnosis
or permission to act.

Only `customer_draft.body_md` is proposed customer copy. Its references use the
public ticket and public checks alone. It does not identify the author, name an
endpoint, quote the timeline or claim recovery. A private report changes neither
the wording nor the references in this part.

## What counts as evidence

Select one active `PUBLIC_REQUESTER` trouble ticket, not a service case or a site
order. The fixture recognizes just two complete timeline comment bodies for
ticket revision 1: `Recovery check v1: available` and
`Recovery check v1: unavailable`. Substitute the exact current revision for `1`.
The server also records the incident's `work_version` when the comment is
posted. Both versions must match the current ticket. A comment naming a future
revision, an unstamped comment or a check from before a reopen cannot qualify,
even when the timestamps coincide. These are **reports**, not trusted telemetry.
Public, tenant and provider notes
must pass the current audience check. A note on another ticket, an old revision,
a ticket title, a description, other prose and attachments are not inputs. No
article scope is required or used.

The original author can withdraw a report from this exercise with a newer
comment `Withdraw recovery check: <timeline-id>` on the same ticket under the
same role and visibility. A matching withdrawal stays effective across clock
corrections and changes to the order in which stored rows are read. Both
comments remain in the timeline. The window for checks
and draft review is **under 15 minutes** from each record's creation. The
fixture counts current reports and their first matching withdrawals together.
It refuses more than 64 of these entries or more than two active reports.
The three citations must cover the ticket and every eligible check. Read the
timeline manually on refusal.

## Try the disagreement

Use Bash and `jq` with a [new disposable store](../README.md#try-a-private-local-database).
Stop after `CreateTenant`. Keep workers off. First prepare a synthetic ticket,
one waiting delivery, an internal note and a public observation. These normal
setup commands change the fixture. **Do not use them on a real case.**

```bash
set -euo pipefail
./openmsp call RegisterHubSubscription '{"tenant_id":"acme","tmf_api_code":"TMF621","callback_url":"https://receiver.example.test/receive"}' >/dev/null
./openmsp call CreateWorkItem '{"tenant_id":"acme","kind":"TROUBLE_TICKET","title":"Checkout offline","visibility":"PUBLIC_REQUESTER"}' >/dev/null
./openmsp call AppendTimelineEntry '{"tenant_id":"acme","work_item_id":"INC-1","visibility":"MSP_INTERNAL","body_md":"Recovery check v1: unavailable"}' >/dev/null
public_id=$(./openmsp call AppendTimelineEntry '{"tenant_id":"acme","work_item_id":"INC-1","visibility":"PUBLIC_REQUESTER","body_md":"Recovery check v1: available"}' | jq -er .entry.id)
snapshot() {
  ./openmsp call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"INC-1"}' | jq -cS '.work_item | del(.sla_timers)'
  ./openmsp call ListWebhookDeliveries '{"tenant_id":"acme"}' | jq -cS '.deliveries | select(length == 1)' -e
}
before=$(snapshot)
./openmsp call PreviewIncidentAnalysis '{"tenant_id":"acme","work_item_id":"INC-1"}' | jq .brief
```

An administrator reviews the [policy](model-policy.md) before activating it.
Use version `2` with one unit for this exercise. Stop if the preview shows
different evidence or limits.

```bash
selection='{"tenant_id":"acme","expected_version":0,"settings":{"model_id":"local-quote","model_version":"2","evidence_types":["incident_recovery"],"usage_ceiling":1}}'
preview=$(./openmsp call PreviewLocalModelPolicy "$selection")
jq '{settings,remaining_units,max_citations,simulated}' <<<"$preview"
```

```bash
jq --argjson selection "$selection" '$selection + {preview_token,enabled:true,idempotency_key:"approve"}' <<<"$preview" |
  ./openmsp call SetLocalModelPolicy - >/dev/null
unset preview
draft=$(./openmsp call DraftIncidentReply '{"tenant_id":"acme","work_item_id":"INC-1","idempotency_key":"review-one"}')
jq '{staff_brief,customer_draft}' <<<"$draft"
review=$(jq '{tenant_id:"acme",work_item_id:"INC-1",usage_id,review_token,follow_up:"last_occurrence"}' <<<"$draft")
edited=$(./openmsp call ReviewIncidentReply - <<<"$review")
jq -r .customer_draft.body_md <<<"$edited"
```

The [draft command](reference/model-policy.md#draftincidentreply) consumes one
unit in the policy's writer transaction. With current permission, policy and
public visibility, an exact retry recovers only accounting, even after
resolution or closure. A closed or resolved ticket never yields new text.
[Review](reference/model-policy.md#reviewincidentreply) rechecks this paid draft
without another debit, even if that was the last unit. Change `follow_up` to
`affected_tasks` or `current_status` for a different question. For free edits
use a private local editor; never send the edited text back as model input.
Only the generated wording is checked. A responder must review their own edits
for supported claims and sensitive details.

Withdraw the observation as its original author. Expect **409** on reuse.
Discard the text and token even on refusal. Confirm the ticket (apart from
read-time clocks) and waiting delivery are unchanged.

```bash
jq -n --arg id "$public_id" '{tenant_id:"acme",work_item_id:"INC-1",visibility:"PUBLIC_REQUESTER",body_md:("Withdraw recovery check: "+$id)}' |
  ./openmsp call AppendTimelineEntry - >/dev/null
if ./openmsp call ReviewIncidentReply - <<<"$review" >/dev/null; then
  echo 'Unexpected reuse' >&2
  exit 1
fi
unset draft edited review
test "$(snapshot)" = "$before"
```

There is no saved draft to delete. Clear any local copies too. Recheck immediately
before each reuse; changes to the company, reader, role, assignment, policy,
work revision or current reports can invalidate the result. A token is not a
send authorization or a lock on future edits. A separate human decision and
the normal [reply](reference/workspace.md#appendtimelineentry) or
[action review](actions.md) are still required. Never post the staff brief,
token or complete JSON. No command here can recall a copy already taken.

## Evidence and limits

Run `blood test tests/model_policy tests/state/incident_draft.blood --engine native`
from the checkout root. The [bounded model](verification/service-desk.md#investigate-incidents-and-page-responders)
and [scenarios](../tests/model_policy/incident.blood) check both projections,
role changes, the expiry boundary, withdrawal, encrypted reopen, refusal and
unchanged case and delivery rows. They do not measure human performance.
The [paired exercise](verification/incident-draft-comparison.md) is ready for
new and experienced responders. No human trials have been recorded.

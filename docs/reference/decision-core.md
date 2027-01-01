# Service decisions

[Command reference](../reference.md) · [Walkthrough](../service-decisions.md) · [Verification](../verification/decision-core.md)

Start with an [accepted service](service-activation.md) at an active site. One review follows a purchased item on one delivery under one effective customer duty. Choose a [measurement period](decision-period.md), [change or continuity exercise](decision-transfer.md), [supplier commitment](decision-renewals.md) or [outcome](decision-outcome.md). [Financial decisions](decision-finance.md) have their own authority and evidence.

An owner, company operator or currently assigned provider operator selects the service. Company administrators act on the buyer side of these decisions. The [route access class](../reference.md#read-an-entry) is only the first check. The server checks the current company, site and rights on every read, write, retry and download.

| Kind | Customer access in addition to `VIEW` | Provider starts with |
| --- | --- | --- |
| `PERIOD` | `SIGN_OFF` | `ProposeServicePeriod` |
| `CHANGE` | `SIGN_OFF` | `ProposeServiceChange` |
| `RENEWAL` | `SUBSCRIPTIONS` | `ProposeSupplierRenewal` |
| `EXIT` | `SIGN_OFF` | `PlanServiceExit` |
| `OUTCOME` | `SIGN_OFF` and `BILLING` | `ProposeServiceOutcome` |

Every actor must remain available. A suspended account cannot read, write or recover a saved reply. A provider operator’s evidence remains tied to the reviewed assignment. A customer needs additional rights for particular decisions. Authority can expire or be withdrawn, including through a parent grant. A replacement grant leaves the earlier approval tied to its original authority.

### Submit a decision

Send an object containing `site_id`, a new `idempotency_key` and the documented `input`. Owners and assigned provider operators must also specify `tenant_id`. Use the acting principal's `scope_token` on a new proposal. For later edits, replace it with `decision_id`, `expected_version` and the acting principal's `review_token`. The following example shows the outer shape of a review. Substitute the current site, ID, version, key and token.

```json
{
  "site_id": "site-id",
  "decision_id": "decision-id",
  "expected_version": 4,
  "review_token": "from-the-current-detail",
  "idempotency_key": "store-review-4",
  "input": {
    "decision": "CHALLENGE",
    "reason": "The maintenance notice names another circuit.",
    "evidence_reference": "buyer/notice",
    "source_version": 2
  }
}
```

An accepted edit returns `decision` with `id`, `site_id`, `kind` and `version`. Follow it with a new read. Retry a lost acknowledgement with the original key and identical request. Saving the projection as a reusable credential will fail. Check invalid fields on HTTP 400, current rights on 403 and changed evidence, duplicate obligations or an invalid transition on 409. A rejected transaction leaves the record, audit trail and secondary writes unchanged.

Each action accepts a typed `input` of at most 32 KiB in canonical form. Ordinary edits stop at 512 revisions or a 256 KiB record. A review can have up to 64 financial proposals. Accounting receipts, settlements, supplier execution receipts and supplier verification can still reconcile existing decisions up to revision 704 and 512 KiB. Keep sources concise. Larger histories need a separate archival design.

## ListServiceDecisionScopes

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Provider staff supply `site_id`. Optional filters are `service_id` and `kind`. Each paged `scopes` entry has a `scope_token` and a `scope` with the acceptance, service graph, activation, order, subscription, effective term, applicable customer clause, quantity and price. For `kind` set to `OUTCOME`, `outcome_work` gives eligible incident choices. Up to 512 combinations are supported per site. No active signed delivery, purchased line or supported customer duty means there is no eligible selection.

## ListServiceDecisions

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and optionally `kind`, `service_id` and `page`. The filters and audience are applied first, then every authorized visible record is ranked before the page boundary. Actionable records come first: overdue, due now, future-dated and undated actions in that order. Waiting work owned by another role is promoted when its deadline arrives. Held and read-only records keep their previous `updated_at` descending, `id` ascending order. Ties use the nearest deadline for actionable or due work, then `updated_at` descending and `id` ascending.

The paged `decisions` contain only visible records, including the service, item, duty, agreement version, status and timestamps. Each row includes `review` with `state` (`ACTION_REQUIRED`, `WAITING`, `HELD` or `READ_ONLY`), `action_required`, `action`, `role`, `deadline`, `deadline_at`, `overdue`, `due_now`, `priority`, `reason` and `held_reason`. On actionable rows `operation` names the command and `variant` identifies a specific form when needed, such as an authorized proposal ID. Both are empty for other states. These fields guide navigation; the server checks authority and revision again at submission. Optional evidence corrections and adjustments may remain available even when no decision is due.

For periods, `comparison` and `response_overdue` distinguish missing observations from a late response. Provider staff also see the assigned reviewer and escalation status. The customer sees only the customer side of a renewal, including its priority.

## GetServiceDecision

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `decision_id`. The response includes `decision.details`, the current version, `review_token`, `current` and the live `review` object described for `ListServiceDecisions`. The `current` flag describes the signed service scope; a changed scope can still permit a historical review action while blocking a new remedy. Check the specific approval, evidence and timing rules as well. Operators receive `scope`. Financial views are filtered by party and billing rights. A supplier claim is private. Only an authorized finance owner can retrieve an approved accounting packet.

In the [workspace](../workspace.md), the detail page leads with the service and a review header stating the decision required, responsible role or permitted owner, date or deadline, allowed action and any reason it is held or read-only. Identifiers, clause versions and **Review history** remain directly below. A permitted download returns a JSON attachment scoped to the site, delivery, decision, version and purpose. A stale link requires a fresh read. Permission can be withdrawn for subsequent downloads. Recipients remain responsible for copies already taken.

## ListServiceDecisionHistory

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `decision_id` and an optional `page`. Use the [standard page controls](../reference.md) with a default and maximum of 12 snapshots. The server rejects malformed controls with 400 before applying this limit. `events` lists immutable snapshots newest first, independent of the live decision priority order. Each snapshot is projected again for the current audience. History contains no live `review` object, reusable review token, editable action or authorized export. Operator names and private supplier or accounting details stay out of the customer projection. A private action leaves the revision number in the sequence and hides its name from the customer.

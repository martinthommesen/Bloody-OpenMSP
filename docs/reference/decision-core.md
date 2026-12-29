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

Owners and assigned provider operators must specify `tenant_id` on reads and writes. Each write takes `site_id`, a fresh `idempotency_key` and the command's `input` object. Read the current values as the person who will submit the request.

- To start a decision, use the `scope_token` from [ListServiceDecisionScopes](#listservicedecisionscopes).
- To edit a decision, call [GetServiceDecision](#getservicedecision). Copy `decision.id` into `decision_id`, `decision.version` into `expected_version` and `decision.review_token` into `review_token`.

The following example shows a customer challenging a period review. Substitute the current site, ID, version, key and token.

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

Provider staff supply `site_id` and can narrow the list to one delivery with `service_id`. Each paged `scopes` entry has a `scope_token` and a `scope` with the acceptance, service graph, activation, order, subscription, effective term, applicable customer clause, quantity and price. A scope requires an active signed delivery, a purchased line and a supported customer duty. The server checks the limit of 512 purchase and duty combinations before paging. Starting a decision checks the whole site.

Set the optional `kind` to `OUTCOME` to include `outcome_work` on each entry. The same scopes appear even when no incident is eligible. Choose an incident from the selected scope's list before [proposing an outcome](decision-outcome.md#proposeserviceoutcome).

## ListServiceDecisions

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and optionally `kind`, `service_id` and `page`. The paged `decisions` contain only visible records, including the service, item, duty, agreement version, status and timestamps. For periods, `comparison` and `response_overdue` distinguish missing observations from a late response. Provider staff also see the assigned reviewer and escalation status.

Each period row includes `activation_id` and `activation_version` from the purchase selected when the review opened. Use them to distinguish purchases covering the same delivery, item and dates.

## GetServiceDecision

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` and `decision_id`. The response includes `decision.details`, the current version, `review_token` and `current`. The last flag describes the signed service scope. Check the specific approval, evidence and timing rules as well. Operators receive `scope`. Financial views are filtered by party and billing rights. A supplier claim is private. Only an authorized finance owner can retrieve an approved accounting packet.

For a period, compare `decision.activation_id` and `decision.activation_version` with `activation.id` and `activation.version` from [GetServiceActivation](service-activation.md#getserviceactivation). The activation can change after the review opens. Submit the decision's own ID, version and token when voting.

In the [workspace](../workspace.md), use **Review history** to compare revisions. A permitted download returns a JSON attachment scoped to the site, delivery, decision, version and purpose. A stale link requires a fresh read. Permission can be withdrawn for subsequent downloads. Recipients remain responsible for copies already taken.

## ListServiceDecisionHistory

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `decision_id` and an optional `page`. Use the [standard page controls](../reference.md) with a default and maximum of 12 snapshots. The server rejects malformed controls with 400 before applying this limit. `events` lists immutable snapshots newest first. Each snapshot is projected again for the current audience. History contains no reusable review token, editable action or authorized export. Operator names and private supplier or accounting details stay out of the customer projection. A private action leaves the revision number in the sequence and hides its name from the customer.

Each period snapshot retains the original `decision.activation_id` and `decision.activation_version` even after the assignment ends. [Activation history](service-activation.md#listserviceactivationhistory) remains a separate staff read.

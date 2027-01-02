# Review a measured service period

[Shared request and access rules](decision-core.md) · [Worked example](../service-decisions.md#shared-carrier-example) · [Verification](../verification/decision-core.md)

One accepted service, purchased item and customer duty define the scope. Every write takes the [shared envelope](decision-core.md#submit-a-decision). Use UTC timestamps at whole seconds. A versioned evidence reference starts with a letter or digit and contains up to 160 ASCII letters, digits, underscores, hyphens, periods or slashes. Use references cleared for the customer. Keep operational notes and supplier records private.

For an approval, review, finding or repair check, `input` includes `decision`, a one-line `reason`, `evidence_reference` and positive `source_version`. Only `REPAIR` and `VERIFIED` include `work_item_id` and `work_version`.

## ProposeServicePeriod

Write · Access `operations` · Scope `tenant` · Retry `require_key`

A provider selects a scope and proposes one half-open grid in one effective term, starting no earlier than the current second. The delivery, clause and subscription revisions are fixed. The schedule covers at most 366 days and 527,040 slots. Each slot is 1–86,400 seconds and divides the period exactly. Use `MINUTE` with a 60-second step for exact downtime, or `SAMPLE` for a sample ratio. Split the period at a term change.

Schedules for the same delivery, item, duty and agreement cannot overlap within one purchased subscription term. Two purchases may cover the same dates. Check `activation_id` and `activation_version` on the list, detail and history before approving: they identify the signed assignment at proposal time, not the latest assignment. This does not expose the provider's purchase terms or permit duplicate supplier claims.

This synthetic `input` covers 30 days. Choose future dates and replace the witness and reviewer with current authorized people. A 99.9% target is 999,000 parts per million. A 5% credit rule is 500 basis points. A credit-bearing period must fit one UTC billing month and one monthly line. The server checks the basis in currency minor units against the prorated value of that term before accepting a schedule. Set both credit fields to zero when there is no such rule.

```json
{
  "boundary": "Managed store connectivity",
  "unit": "MINUTE",
  "starts_at": "2027-04-01T00:00:00Z",
  "ends_at": "2027-05-01T00:00:00Z",
  "step_secs": 60,
  "min_coverage_bps": 9900,
  "fresh_for_secs": 604800,
  "provider_source": "operations-meter",
  "witness_source": "branch-probe",
  "witness_actor": "witness",
  "witness_role": "requester",
  "resolver": "pager-1",
  "allow_maintenance": true,
  "challenge_by": "2027-05-02T00:00:00Z",
  "target_ppm": 999000,
  "credit_basis_minor": 200000,
  "credit_bps": 500
}
```

Choose two distinct source codes. The named witness is a `requester` or `client` with site sign-off. The independent resolver must be available on the signed support team. The challenge deadline follows period end by at most 90 days. The reporting delay limit is 1 second through 90 days. Choose coverage between 1 and 10,000 basis points.

Only an owner can include a private `standing` object for a separate supplier claim. It requires a supplier `agreement_id`, `version`, `clause_id`, `standing_reference`, `standing_version`, `file_before` and `maximum_minor`. Use a positive authorized amount and an exclusive filing deadline within 365 days after period end. Customer approval confers no supplier standing.

## DecideMeasurementSchedule

Write · Access `any` · Scope `tenant` · Retry `require_key`

A different customer signatory gives `APPROVE` or `DECLINE`. A credit rule additionally requires `APPROVE` and `BILLING` site rights. Approve no later than the first instant of the period. A changed or expired draft can still be declined and replaced. A declined schedule remains in history. An approved schedule starts at `MEASURING`, including when there are no incidents. A later change of approval authority requires review.

An exact retry rechecks the rights for that schedule, even after a decline. Recovering the original receipt does not renew the earlier approval. A new request with the old revision conflicts.

## RecordPeriodEvidence

Write · Access `operations` · Scope `tenant` · Retry `require_key`

After period end, the provider records its permitted source's summary. Use the same scope and the first or a strictly higher `source_version`. The evidence author must differ from the resolver, buyer approving the schedule and named witness. Provide an observed completion time, a report denominator, observed count, `quality` of `CLEAR` or `NOISY` and optional `losses` and `gaps`. The example reports one hour of lost service and a proposed 20-minute exclusion.

```json
{
  "source": "operations-meter",
  "reference": "provider/april",
  "source_version": 1,
  "observed_at": "2027-05-01T00:00:00Z",
  "denominator": 43200,
  "covered": 43200,
  "quality": "CLEAR",
  "losses": ["2027-04-14T10:00:00Z/2027-04-14T11:00:00Z"],
  "maintenance": {
    "reference": "notice/approved-3",
    "source_version": 1,
    "starts_at": "2027-04-14T10:00:00Z",
    "ends_at": "2027-04-14T10:20:00Z"
  }
}
```

Use half-open intervals on the agreed grid. Each list can contain up to 128 intervals. The server rejects overlap, including any claim that a missing interval was unavailable. A quiet report has no losses. An exact-minute report needs complete coverage. Partial sample reports need the agreed minimum and identified gaps accounting for every missing sample. Only a permitted, separately evidenced maintenance interval inside the reported loss can be considered for exclusion. A reference retains its purpose across corrections. Changing a maintenance window requires a higher notice revision, even if a later report omitted the notice.

Use `causal_source_id` to identify the original probe or meter behind a report, even if another system relays it. Use the evidence reference syntax. If either report supplies this field, both reports must identify different origins. A missing counterpart or shared origin returns `NOT_INDEPENDENT` on comparison and leaves availability unknown. Corrections must keep identifying the origin. The decision view hides these IDs. Verify the provenance of supplied IDs separately; the service cannot detect an undisclosed shared feed.

A report observed before completion or received beyond the agreed delay stays stale. An initial stale report can document a gap. A stale correction to a valid report returns 409 and leaves the accepted report and review in place. An accepted correction clears the previous selection and vote, leaves an open repair in place and voids a pending customer credit proposal. An authorization or receipt needs separate reconciliation.

## SubmitPeriodWitness

Write · Access `any` · Scope `tenant` · Retry `require_key`

Only the named, currently authorized witness can send the independent report. Use the same fields as the provider, with the independent `source` and reference and without `maintenance`. The witness may report first. Expected sources and the denominator come from the approved schedule. Check `details.expected`, `comparison`, `count_all` and `with_exclusion` on the decision.

Missing sources, stale or noisy reports, denominator mismatch, inadequate coverage and contradictory intervals keep availability unknown. Both sources must agree on covered slots and unavailable intervals. The result uses the unrounded ratio to check the target. The display rounds to four decimal places. No monetary proposal exists at this step.

## ReviewServicePeriod

Write · Access `any` · Scope `tenant` · Retry `require_key`

An independent customer signatory responds with `AGREE`, `CHALLENGE` or `UNAVAILABLE` and the dated reference. Agreement requires matching evidence. Use a challenge for a disputed maintenance window or coverage claim. If a signed period remains unanswered at `challenge_by`, [Tick](workspace.md#tick) assigns one escalation to the named reviewer. A later reply remains possible and carries a late marker. Silence grants no permission.

## ResolveServicePeriod

Write · Access `operations` · Scope `tenant` · Retry `require_key`

The named independent reviewer checks the evidence and records one of the following decisions. A replacement agreement taking effect exactly at period end still permits a historical finding. The same purchase, acceptance, topology, signing authority and original terms must cover the whole period. A mid-period break blocks a finding. Check `ready_for_finding` for the historical review and `current` for a new financial proposal.

| Decision | Result |
| --- | --- |
| `RECHECK` or `UNRESOLVED` | Reopen customer review or retain the disagreement. Neither produces a finding. |
| `REPAIR` | Attach an open incident or change already [bound to this obligation](agreements.md#bindworkagreement). Include both work fields. |
| `COUNT_ALL` | Use the full eligible set and every supported interruption. |
| `APPLY_EXCLUSION` | Use the supported maintenance alternative. Remove the exempt units from both downtime and eligible units. |
| `CLOSE_NO_REMEDY` | Close explicitly when the full calculation requires no financial proposal. |

The last three require a current approved schedule, matching evidence, a customer agreement or challenge and the reviewer's own evidence. The chosen computation is saved alongside the alternatives. A positive result opens a separate remedy review. No invoice changes.

## VerifyPeriodRepair

Write · Access `operations` · Scope `tenant` · Retry `require_key`

The assigned reviewer gives `VERIFIED` with the original work ID, a later completed work revision and new evidence. This returns the period to customer review. Reopening or changing verified work requires another check before a new finding or export. A fresh note cannot convert a rejected ticket into a completed repair.

## ProposePeriodRemedy

Write · Access `operations` · Scope `tenant` · Retry `require_key`

For a customer credit supply only `kind` set to `CUSTOMER_CREDIT`. The server derives the amount from the reviewed calculation, rounding the configured percentage to the nearest minor unit. There must be a current positive finding and no duplicate financial effect.

A provider with a separately evidenced supplier event can instead supply the following `input` if the schedule has private standing. The event must fall within the period. The pinned supplier clause must apply to the event and remain current, with time left to file. The event and evidence reference are unique across the supplier's service periods in the tenant.

```json
{
  "kind": "SUPPLIER_CLAIM",
  "claim": {
    "event_id": "carrier-break-14",
    "occurred_at": "2027-04-14T10:00:00Z",
    "evidence_reference": "carrier/private-event",
    "source_version": 2,
    "amount_minor": 3500
  }
}
```

Only a separate [finance decision](decision-finance.md#authorizedecisionexport) can authorize either export. A protected site may support a supplier event without owing a customer credit. A claim or supplier payment cannot change another party's reviewed availability.

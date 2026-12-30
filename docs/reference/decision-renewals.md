# Supplier commitments and renewal offers

[Command reference](../reference.md) · [Subscription commands](subscriptions.md) · [Verification](../verification/decision-renewals.md)

Start with one accepted purchase item and its signed customer duty in `ListServiceDecisionScopes`. A provider owner, operator or currently assigned provider operator can prepare the offer. The customer needs `VIEW` and `SUBSCRIPTIONS` to read it. The customer view, including the company administrator's view, omits the supplier, evidence sources, internal reasons, costs and margin. After approval, the customer sees `CUSTOMER_APPROVED` while the provider reviews, plans and verifies the supplier result.

Use the [shared request fields and tenant selector](decision-core.md#submit-a-decision). Create the offer with the selected `scope_token`. For each subsequent write use your own `review_token` from `GetServiceDecision`. Retry the exact request after a lost reply. Reopen the decision after a conflict. `ListServiceDecisionHistory` retains the original offer, assessment, reviews and corrections.

In the workspace, select the purchased service and open a renewal. Enter the permitted supplier snapshot or select **Propose renewal without a supplier snapshot**. A customer reviewer approves or declines the offer. If the snapshot is missing, the operator can record a hold. Replace the offer when the snapshot arrives and obtain a new customer vote before planning. **Replace offer without a supplier snapshot** also requires a new vote and keeps planning blocked.

Return to the provider view to assess an option and enter the exact quantity shown. Complete planning and record the supplier response before the approval deadline. Another operator can verify the result at or after the effective date. The response comparison is available independently of approval.

This is an offline review. No command in this workflow edits a subscription, cancels an account, sends a supplier instruction, posts a charge or releases payment.

## ProposeSupplierRenewal

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Send the supplier agreement ID, version, supplier clause ID and commitment reference in `input` as illustrated below. Both signed promises must apply to this service and duty now and on the proposed effective date. The customer offer uses the purchased unit and monthly rate. An offer of zero units proposes ending the customer quantity. Use whole-second UTC timestamps with a future `approve_before` no later than `notice_by`, which must be no later than `effective_at`.

For a synthetic 100-seat purchase at GBP 20 per month, the following input offers 80 seats at GBP 1,600 per full month. Replace the agreement and purchase identifiers with the selected records and choose dates relative to the test clock.

```json
{
  "supplier_agreement_id": "agreement-id",
  "supplier_agreement_version": 1,
  "supplier_clause_id": "supply",
  "commitment_reference": "bundle/42",
  "source_version": 1,
  "offer_quantity": 80,
  "approve_before": "2027-01-15T08:10:00Z",
  "notice_by": "2027-01-15T08:20:00Z",
  "effective_at": "2027-01-15T08:30:00Z",
  "fresh_for_secs": 3600,
  "feed": {
    "reference": "feed/bundle-42",
    "permitted": true,
    "observed_at": "2027-01-15T08:00:00Z",
    "item_codes": ["connectivity"],
    "quantity": 100,
    "minimum": 70,
    "reserved": 5,
    "spares": 5,
    "unit": "seat",
    "currency": "GBP",
    "unit_minor": 1300
  }
}
```

Include only evidence the provider can use. Omit `feed` entirely when there is no permitted snapshot. A submitted feed requires `permitted: true`. A positive `source_version` identifies this commitment snapshot. Select a freshness limit from 1 through 604800 seconds. The feed expires at that age. Its observation must fall within the signed customer and supplier terms and the active purchase. List up to 32 candidate purchase codes. Only one exact match in the purchased unit and currency allows planning. An empty, ambiguous, stale or incompatible feed leaves the quantity unconfirmed.

The provider forecast holds back five units for other commitments and five spares in this example. Reducing to 90 costs GBP 1,170 per full month and leaves GBP 430 between the customer price and supplier cost. A minimum of 95 raises the proposed purchase to 95. A changed allocation or a lower quantity that would strand existing capacity requires review.

## RefreshSupplierRenewal

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Resubmit a complete offer with a higher source version before planning. Keep the same supplier party, commitment reference and effective date. The customer who voted cannot replace that offer by switching to a provider role. Replacement creates an `OFFERED` revision and requires a new customer vote and eligibility review. Prior decisions remain in history.

A missing snapshot leaves the assessment at `MISSING` and preserves the date of the last observation. A later snapshot cannot move backward, even after a restart. A new offer on another date must also advance the source version for this supplier commitment. After a verified result, choose a later effective date and a snapshot observed at or after the last verification. A snapshot taken at the exact verification time must agree with the verified quantity and unit.

## DecideSupplierRenewal

Write · Access `any` · Scope `tenant` · Retry `require_key`

A customer reviewer with `VIEW`, `SUBSCRIPTIONS` and `APPROVE` sends `decision` of `APPROVE` or `DECLINE` and a visible one-line `reason` before `approve_before`. The author of the original or refreshed offer cannot vote. Approval covers only the customer offer. The provider rechecks the original authority and grant revisions before planning.

## ReviewSupplierRenewal

Write · Access `operations` · Scope `tenant` · Retry `require_key`

After customer approval send `option`, `reason` and `evidence_reference`. Use an opaque reference of 1–160 ASCII characters. Start with a letter or digit. The remaining characters can be letters, digits, periods, slashes, underscores or hyphens. The same format applies to reported and observed evidence.

| Option | Eligibility |
| --- | --- |
| `KEEP` | The existing commitment covers protected demand and the minimum. |
| `REDUCE` | The larger of protected demand and the minimum is positive and below the current quantity. |
| `RENEGOTIATE` | Hold for revised terms and another customer decision. |
| `EXIT` | The offer, other reservations, spares and floor are all zero. |

Eligible reviews become `ELIGIBLE`. A blocked choice becomes `HELD`. Use a refreshed offer to reconsider it.

## PlanSupplierRenewal

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Send the reviewed `option`, its exact forecast `quantity` and a `reason`. The server rechecks the signed customer and supplier terms, entitlement usage, approval deadline, delegated rights and feed. The resulting `PLANNED` record reserves this supplier commitment across sites. It cannot be refreshed or replaced while a receipt or verification is outstanding, even if the notice deadline passes. No action executes automatically.

## RecordRenewalReceipt

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Record one synthetic `result` of `ACKNOWLEDGED`, `REFUSED` or `UNCERTAIN` with a separate `evidence_reference` and positive `source_version`. All three consume the plan. Never retry with a new receipt after a timeout.

An eligible acknowledgement becomes `RECEIPT_RECORDED`. All other results, including a response after the scope changed, become `RECONCILE`. Eligibility ends at `approve_before`, even if `notice_by` is later. In the example, a receipt recorded at 08:10 UTC is already late. Record it for reconciliation. Later verification cannot make that receipt eligible.

## VerifySupplierRenewal

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Choose a provider staff member who neither recorded the receipt nor voted on the customer offer. Supply `permitted: true`, a separate `evidence_reference`, a positive `source_version` and `observed_at`. If the effective state is unknown, omit both `state` and `first_charge`. You can report `state` alone. Include `first_charge` only with the observed state and a finalized charge. For the example above, use the following input at or after the effective date.

```json
{
  "permitted": true,
  "evidence_reference": "reread/39",
  "source_version": 1,
  "observed_at": "2027-01-15T08:30:00Z",
  "state": {"commitment_reference": "bundle/42", "quantity": 90, "unit": "seat"},
  "first_charge": {"reference": "statement/50", "version": 1, "currency": "GBP", "amount_minor": 117000}
}
```

The server compares effective state and the first finalized full-month charge separately. To establish a match, observe the result at or after both `effective_at` and the receipt time. Submit the observation before its age reaches `fresh_for_secs`. The scope and authority must still be current.

Matching both observations can resolve an uncertain response. A refusal or ineligible original action stays in reconciliation. Later checks require a higher observation version and cannot move the observation date backward. A correction can return a previously verified decision to review.

Use a distinct receipt and statement line reference for each commitment. When a supplier statement covers two commitments, qualify each line separately, for example `statement/50/line-1` and `statement/50/line-2`. A line that yields a match or mismatch belongs to that renewal. Raise its version to correct the amount, even after a gap in observations. An early or stale observation remains in history as `UNKNOWN` and leaves the actual first statement line open.

## ReplayRenewalTerms

Read · Access `operations` · Scope `tenant` · Retry `read_only`

Send `site_id`, `decision_id` and `input` containing `proposed_target_secs` from one second through one year. Optionally supply both `work_item_id` and `expected_duty_version` from the customer duty bound to this delivery, agreement version and clause. An owner can find the current customer duty revision in [GetWorkAgreement](agreements.md#getworkagreement). A changed duty version requires a fresh read.

The comparison reuses only a completed first-response timer's recorded active duration. A 2,460-second response meets the signed 3,600-second target and misses a proposed 1,800-second target. Equality counts as missed. Missing and incomplete samples return `UNKNOWN`. The original supplier target is shown separately. This read never advances either clock or changes a signed term.

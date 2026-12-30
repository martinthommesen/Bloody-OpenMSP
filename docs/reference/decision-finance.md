# Financial decisions on service reviews

[Shared request and access rules](decision-core.md) · [Periods](decision-period.md) · [Outcomes](decision-outcome.md) · [Frozen statements](subscriptions.md#getsitebillline)

Use synthetic identifiers. All commands below take the [edit envelope](decision-core.md#submit-a-decision). A single proposal identifies one party and one amount in the signed currency. No command transmits a packet, issues or replaces a bill, initiates a transfer, nets supplier and customer amounts, or confirms settlement by silence. An owner records each explicit financial decision.

The `finance` list separates `OUTCOME_FEE`, `CUSTOMER_CREDIT`, `SUPPLIER_CLAIM`, `FEE_REDUCTION` and `CREDIT_REDUCTION`. Read the exact proposal ID, status, amount, currency and revision before acting. A correction has a `parent_id`. A changed original service can no longer authorize a new fee, credit or claim. An already authorized export can still receive a response, and a reduction on an acknowledged amount can proceed under current customer and finance authority.

## AuthorizeDecisionExport

Write · Access `owner` · Scope `tenant` · Retry `require_key`

A finance owner different from the proposer chooses `AUTHORIZE` or `DECLINE`. Repeat the `proposal_id`, exact `amount_minor` and `currency`, give the offline `system_code` and a `reason`. The service, source evidence, current authority and independence are rechecked on authorization. This example approves one GBP 45.00 outcome.

```json
{
  "proposal_id": "proposal-id",
  "decision": "AUTHORIZE",
  "amount_minor": 4500,
  "currency": "GBP",
  "system_code": "offline",
  "reason": "One accepted departure with independent evidence."
}
```

For a fee or credit reduction, the owner must also be a different person from the buyer who approved that reduction. Changing roles does not make either person independent. Both choices return 403 for the proposer or buyer. If the buyer's grant ends after approval, an independent owner can still decline the reduction. Authorization requires the original approval to remain valid.

On a current finance view, each `PROPOSED` item has `can_decline` and `can_authorize`. The workspace omits the review form when neither choice is available. From revision 512 onward, both flags are false and the workspace explains that the decision has reached its review limit. You can still record receipts and settlements for existing exports up to [revision 704](decision-core.md#submit-a-decision).

For a service credit, add `line` with `bill_id`, one-based `line_number`, the original `digest` and current `remaining_minor` from [GetSiteBillLine](subscriptions.md#getsitebillline). Use a reconciled monthly line on the same subscription and term covering the entire period. The basis cannot exceed that line. The bill must already have been issued. Pending corrections and changed balances stop authorization. The owner who authorizes or downloads a credit must be independent of the proposer, provider report, witness, customer signatories and resolver, even when someone changes roles. An authorized, uncertain, acknowledged or settled credit reserves room on that line. An accounting refusal releases it. A reduction releases only its acknowledged amount.

`DECLINED` closes the proposal. `AUTHORIZED` creates one stable `export_reference`. An eligible owner can retrieve `authorized_export` on a current read until a receipt arrives. A changed work item, expired filing permission or lost consent can put a download on hold. Retain the original reference for reconciliation. A retry cannot generate another export.

## RecordDecisionReceipt

Write · Access `owner` · Scope `tenant` · Retry `require_key`

Record exactly what the receiving system reported. Supply `result` of `ACCEPT`, `REJECT` or `UNCERTAIN` with the fields shown below. Match the original export, system, currency and amount. The versioned reference identifies a unique event across decision and bill receipts. Use whole seconds and chronological event times from authorization through the current time.

```json
{
  "proposal_id": "proposal-id",
  "result": "ACCEPT",
  "export_reference": "reference-from-authorization",
  "system_code": "offline",
  "external_reference": "entry/42",
  "source_version": 1,
  "occurred_at": "2027-05-02T12:00:00Z",
  "amount_minor": 4500,
  "currency": "GBP"
}
```

`UNCERTAIN` requires a later `ACCEPT` or `REJECT` on the same export with a new reference. `REJECTED` ends the export. `ACCEPTED` recognizes the receiving system's acknowledgement and leaves settlement outstanding.

## RecordDecisionSettlement

Write · Access `owner` · Scope `tenant` · Retry `require_key`

After an `ACCEPTED` receipt, supply the same event fields with `result` set to `SETTLE` and an independent settlement reference. The result is `SETTLED`. Only a full matching amount is supported. A repeated reference, second settlement or premature settlement fails.

## ProposeDecisionAdjustment

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Provider staff identify an `ACCEPTED` or `SETTLED` customer credit or fee by `proposal_id`. Give a positive `amount_minor`, `reason`, `evidence_reference` and positive `source_version`. Use a separate reference for each correction. Only a reduction of the acknowledged amount still available is possible. Resolve a pending correction first. The proposal starts at `AWAITING_BUYER`. Supplier claims cannot be adjusted through this path.

## DecideDecisionAdjustment

Write · Access `any` · Scope `tenant` · Retry `require_key`

An independent customer with `VIEW`, `SIGN_OFF`, `APPROVE` and `BILLING` gives the reduction's `proposal_id`, `decision` of `APPROVE` or `DECLINE` and `reason`. Approval makes this separate proposal available for a new finance decision. The finance owner must be independent of both the proposer and the buyer. Both the original amount and subsequent corrections remain in history.

# Sell and bill a subscription

A company buys support for two cold rooms at one site. The provider prices each room per calendar month, charges once for activation and meters extra inspections. The same workflow can price a software seat, a circuit or another service with whole units. [Sites](sites.md) belong to one company. Moving a site between departments preserves its subscription history.

Use the [command reference](reference/subscriptions.md) for all fields. Start with an active tenant named `acme` in a [disposable local store](../README.md#try-a-private-local-database). Use synthetic data only. Local `call` acts as the provider owner. Use authenticated requests with distinct actors to exercise customer review and independent approval.

Use [site orders](site-orders.md) for customer purchases with approval and installation. Completion creates one subscription with a server-assigned `site_order_id`. Direct subscription entry cannot set that field or start fulfillment.

To inspect effective rates or change a subscription in the browser, open [Service orders](workspace.md#buy-a-service-at-a-site), select the site and choose **Subscriptions**. See [included use and customer changes](entitlements.md) to track allowances, reserve capacity and review requests.

For the signed-in workspace and the handoff to an external accounting system, see [Reconcile and deliver a site bill](finance.md).

## Set authority

| Actor | Allowed work |
| --- | --- |
| Provider owner | Publish prices, record usage or one-time items, change terms, review adjustments and issue bills. |
| Company administrator | Purchase an available plan at its published rate starting now or later, inspect terms, propose corrections and access bills for the company. |
| Client or requester with `SUBSCRIPTIONS` | Read offered plans, effective contracts and entitlement balances at the granted site. With `ORDER`, request a change and track its outcome. |
| Client or requester with `BILLING` | Read charges, preview bills, propose adjustments and download issued bills at the granted site. |
| Client or requester with `BILLING` and `APPROVE` | Accept or dispute a proposed adjustment. |

Each customer grant also requires `VIEW`. A group, department or team association grants no financial authority. Read, write, export and retry all require current access. Suspending a site blocks site-level access until restoration. To stop charging, suspend the subscription separately.

## Record the sale

Use Bash and [jq](https://jqlang.org/) to create the site and publish a reviewed plan. Keep `site.id`, `plan.id` and `plan.version`.

```sh
./openmsp call RegisterSite '{"tenant_id":"acme","code":"north","name":"North depot","idempotency_key":"north"}'
plan='{"tenant_id":"acme","code":"room-care","name":"Cold room support","unit":"room","currency":"EUR","monthly_unit_minor":2800,"activation_unit_minor":100,"meters":[{"code":"visit","unit":"inspection","unit_minor":75}]}'
review=$(./openmsp call PreviewSubscriptionPlan "$plan")
printf '%s\n' "$review" | jq -e '.review'
```

Check the proposed terms and affected purchases. When they match the [intended plan](publication.md), publish with this owner's token.

```sh
request=$(jq -cn --argjson plan "$plan" --argjson review "$review" '$plan + {review_token:$review.review_token,idempotency_key:"care-plan"}')
./openmsp call ConfigureSubscriptionPlan "$request"
```

Only a provider owner can import a historical start. A company administrator should omit `starts_at` to buy now, or select a future instant. An exact retry after the start still returns the original purchase.

Send this body to [CreateSubscription](reference/subscriptions.md#createsubscription) after replacing the IDs. The fresh plan has version 1. Each order line should use its own stable reference. The first successful sale reserves that reference throughout the company. If a response is lost, retry with the identical body and key.

```json
{
  "tenant_id": "acme",
  "site_id": "replace-with-site-id",
  "plan_id": "replace-with-plan-id",
  "expected_plan_version": 1,
  "quantity": 2,
  "starts_at": "2026-02-01T00:00:00Z",
  "external_order_ref": "north-care/line-1",
  "idempotency_key": "north-care-sale"
}
```

The response includes `subscription.id`. Read it with [GetSubscription](reference/subscriptions.md#getsubscription). The purchased plan and meter rates remain pinned when another revision is published or a plan is withdrawn. A new sale must use the available revision. The provider owner can use [ChangeSubscription](reference/subscriptions.md#changesubscription) directly or [approve a customer request](entitlements.md#follow-a-request). A change preserves the subscription ID, currency and end date. Renewal extends the end of a fixed term.

For example, reduce coverage to one room halfway through February. Use the returned subscription version.

```json
{
  "tenant_id": "acme",
  "site_id": "replace-with-site-id",
  "subscription_id": "replace-with-subscription-id",
  "expected_version": 1,
  "action": "CHANGE",
  "effective_at": "2026-02-15T00:00:00Z",
  "quantity": 1,
  "idempotency_key": "north-care-resize"
}
```

For reports with several readings, see [meter imports](meter-import.md). For an individual charge, record three inspections via [RecordSubscriptionCharge](reference/subscriptions.md#recordsubscriptioncharge). Use the latest contract version even for usage that occurred earlier. The occurrence chooses the historical meter rate. Never reuse a charge reference in another request.

```json
{
  "tenant_id": "acme",
  "site_id": "replace-with-site-id",
  "subscription_id": "replace-with-subscription-id",
  "expected_version": 2,
  "kind": "USAGE",
  "meter_code": "visit",
  "quantity": 3,
  "occurred_at": "2026-02-18T12:00:00Z",
  "external_charge_ref": "inspection-42",
  "idempotency_key": "north-care-visits"
}
```

## Check the amount

Use [PreviewSiteBill](reference/subscriptions.md#previewsitebill) with `tenant_id`, `site_id`, `currency` set to `EUR` and `billing_period` set to `2026-02`. Expect four lines totaling **4,625 minor units**.

| Line | Calculation | Amount |
| --- | --- | ---: |
| Activation | 2 rooms × 100 | 200 |
| First 14 days | 2 rooms × 2,800 × 14 ÷ 28 | 2,800 |
| Last 14 days | 1 room × 2,800 × 14 ÷ 28 | 1,400 |
| Metered inspections | 3 × 75 | 225 |

The currency determines the meaning of a minor unit. Supply amounts as integers and use exact integer arithmetic when consuming JSON. Rates, extended prices and running bill totals must fit a signed 64-bit integer. Quantities are positive whole numbers. A bill can have a negative total when credits exceed charges. Different currencies never share a bill.

Intervals include the start and exclude the end. Monthly charges use each effective rate times quantity times active seconds divided by the UTC calendar month's exact seconds. Carry the fractional remainder between lines of one subscription and round its cumulative amount half up. Rounding each line independently can change the bill. Charge activation once at the first positive active interval, using its effective quantity and price. Renewal and resumption do not trigger another activation.

## Keep a month billable

Each site and currency has its own running total in integer minor units. Every line and every running total must fit from −9,223,372,036,854,775,808 through 9,223,372,036,854,775,807. Rates, quantities and adjustment magnitudes are nonnegative. Only an approved credit subtracts from the balance.

OpenMSP checks a new subscription, change, manual charge, [meter file](meter-import.md) or adjustment approval before saving it. A sale late in a month may fit its first prorated bill and exceed the limit in the next full month. Reducing service can also lower a balance below the minimum when credits already apply.

If a request exceeds this range, check the currency, unit scale, quantities and effective dates. A failed charge leaves the source reference available. A failed approval leaves the proposal open for rejection or a later decision. Each statement adds recurring and activation fees, then posted charges, then approved corrections in ascending source ID order within each group. A later credit cannot rescue an earlier out-of-range subtotal.

## Change or end service

- The start is inclusive. Before it, the status is `PENDING`. Leave the end out for ongoing service. A fixed term expires at its exact end, including when previously suspended.
- Submit changes in effective time order. A later revision at the same instant supersedes the earlier one. Query `at` to inspect scheduled terms. The returned `version` always identifies the current record for a new edit.
- `SUSPEND` stops active service and recurring charges. `RESUME` reactivates a suspended subscription. `CANCEL` is final. To cancel a pending sale before its first charge, schedule cancellation at its start.
- `RENEW` extends a fixed term. A late renewal leaves any gap uncharged. A renewal does not remove a suspension.
- A new term must start after the instant of an approved customer change. It cannot precede an already scheduled revision, rewrite a posted occurrence at or after its effective instant or enter a closed month. Correct billed amounts with an adjustment.

## Close the month

1. Reconcile the preview and posted charges. Resolve any pending adjustments. A debit needs customer acceptance first. A disputed proposal can only be rejected. A credit or debit requires an explicit approval by a provider owner distinct from the proposer and customer reviewer. Only approved adjustments affect the balance.
2. At or after midnight UTC on the first day of the following month, send [IssueSiteBill](reference/subscriptions.md#issuesitebill) with the preview selectors, `expected_digest` copied from `bill.digest` and a new idempotency key. Review again after a conflict. Close months in sequence for each site and currency, starting with the first subscription start month. For individual issue, include empty months too. To omit an empty interval after definitive cancellation, use a [reviewed company close](monthly-close.md#handle-a-cancelled-subscription).
3. Keep `bill.id`. Use [GetSiteBill](reference/subscriptions.md#getsitebill) to read the frozen record. [Correct a line](#reverse-an-issued-line) in a later open month, including after the customer cancels service.
4. [ExportSiteBill](reference/subscriptions.md#exportsitebill) returns the issued record as JSON or line items as CSV. Verify `sha256` over the exact UTF-8 content, preserving CRLF in CSV. CSV escapes quoted fields and adds an apostrophe to text starting outside ASCII letters or digits. Use JSON for exact original labels. Neither export includes private order references, actor identities or adjustment reasons.

The preview digest identifies what was reviewed. The export hash covers the delivered text. These local records do not process payments, apply taxes or exchange rates, send invoices or integrate with a statutory accounting system. The separate [usage statements](usage.md) measure platform activity. They never create commercial charges.

## Reverse an issued line

To return part of a service fee, look up [GetSiteBillLine](reference/subscriptions.md#getsitebillline) with the site, issued bill and one-based line number. Monthly service and activation can have the same subscription and source revision. Use the number on the frozen statement. For each correction record a customer-safe reference that no other correction at this site uses.

For a USD 14.00 February line with no earlier reversal, propose a USD 5.25 credit with [ProposeBillingAdjustment](reference/subscriptions.md#proposebillingadjustment). Replace the selectors and digest with the reviewed line. The target month must still be open.

```json
{
  "tenant_id": "acme",
  "site_id": "SITE_ID",
  "subscription_id": "SUBSCRIPTION_ID",
  "billing_period": "2026-03",
  "purpose": "REVERSAL",
  "adjustment_ref": "service-credit-17",
  "related_bill_id": "BILL_ID",
  "related_bill_digest": "REVIEWED_DIGEST",
  "related_line_number": 2,
  "expected_remaining_minor": 1400,
  "amount_minor": 525,
  "reason": "Agreed reduction for interrupted support",
  "idempotency_key": "credit-17-submit"
}
```

Approval leaves 875 minor units available. Pending proposals do not reserve this amount. If two proposals used the same balance, the first approval makes the other stale even when both amounts would fit. Reject and re-propose against the new balance. A retry of an earlier write returns that write's receipt. Read the line again for its current balance.

A correction is a new entry. An approved reversal of a credit creates a debit after customer acceptance. It leaves the earlier charge's consumed allowance intact. Trace `origin.bill_id` and `origin.line_number` one step at a time to inspect a longer history. A `GOODWILL` credit or an `UNBILLED` debit stands on its own and must omit all four reversal fields.

## Verify or extend

Start at [the dispatcher](../domains/subscriptions/commands.blood). [Plans](../domains/subscriptions/plans.blood), [term history](../domains/subscriptions/history.blood), [changes](../domains/subscriptions/changes.blood), [posted charges](../domains/subscriptions/charges.blood), [adjustments](../domains/subscriptions/adjustments.blood), [line balances](../domains/subscriptions/corrections_source.blood), [pricing](../domains/subscriptions/rating.blood), [monthly closure](../domains/subscriptions/bills.blood) and [export](../domains/subscriptions/export.blood) each own one decision. The [billing access rules](../domains/billing/access.blood) distinguish provider authority from site access. [Amount checks](../domains/billing/amounts.blood) cover currency, whole quantities and conversion to signed minor units. The [verification index](verification.md) lists the finite model bounds.

The [statement assessment](../domains/subscriptions/assessment.blood) compares the issued copy with its original sources. Corrections and accounting transfers use this result. [Reconciliation](../domains/finance/reconciliation.blood) also compares any figures supplied by the caller. See [an example](finance.md#compare-and-transfer). The [billing records](../domains/billing/records.blood) keep the transfer status available to both the statement list and the accounting tools.

[Charge checks](../domains/subscriptions/capacity.blood) and [contract forecasts](../domains/subscriptions/horizon.blood) share the statement pricing rules. The sum of peak rates, activation fees and absolute posted amounts gives a conservative upper bound. Only when this bound is too large does the forecast need to price individual months. It checks the month of each effective date and end, each following month, and each month with a posted charge or approved correction. Between those dates, an ordinary full month costs the same for every calendar length. The calculation covers complete UTC months supported by the time library.

Run the [behavior tests](../tests/subscriptions/) with `blood test tests/subscriptions --engine native`. Run the [generated pricing property](../tests/billing_proration.blood) with `blood test tests/billing_proration.blood`.

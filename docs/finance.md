# Reconcile and deliver a site bill

For multiple billable readings, [import a meter file](meter-import.md) before closing the month. Provider owners can [review several sites together](monthly-close.md), handle gaps after cancellation and check accounting reports.

Open **Billing** and select the company site. Or follow **Billing periods** on the site. For an API client, see the [finance commands](reference/finance.md) and [billing commands](reference/subscriptions.md). Start with an [active subscription](subscriptions.md). Each site and currency has its own UTC calendar.

| Who | What they can do |
| --- | --- |
| Site billing reader | Inspect charges, preview months, read and reconcile statements, download statement copies and propose corrections. |
| Client or requester with both billing and approval rights | Also accept or dispute a correction on behalf of the customer. |
| Company administrator | Read billing records and propose corrections across the company's active sites. |
| Provider owner | Record charges, decide corrections, issue bills and manage private accounting transfers. |

An operator's site role covers support and viewing only, so operators cannot open Billing. A customer can open the site chooser before receiving access. It stays empty until a site qualifies.

Customers need an active site grant with `VIEW` and `BILLING`. Revoking it blocks further reads and downloads, including old links. Holding `SUBSCRIPTIONS` or belonging to a team does not give billing access. Customer statements omit purchase references, internal reviewers, import destinations and external receipts.

## Review a software renewal

### Open a saved review in Billing

A provider owner can enter the `review_id` from `ImportRenewalReview` under **Billing → Review ID**. Choose **Open renewal review** in the company that owns both deliveries. The original charge and seat assignments come from the imported statement. The shared cloud cost appears below the seat list. With zero activity, the entire charge remains unallocated.

Choose **Open seat** to check the assignment at import, last use and later observations. Only the owner who imported the review can retain a seat or propose a reclaim. A duplicate can be active or unused. Only unused seats without an exemption qualify for a proposal.

Any provider owner can recheck the seat. Enter a later observation in UTC, selecting **Unknown usage or different assignee** if the assignment changed or cannot be verified. A switch between vacant and assigned, new use or unknown usage blocks the reclaim. Use **Approve reclaim** within 24 hours of an unchanged observation and before renewal. Retaining a seat cancels its estimate.

After renewal, owners can still record usage for an open proposal or approved seat until the later statement is reconciled. Open the review again after the comparison to check confirmed savings, remaining seats and any reduction unrelated to an approved reclaim. A stale decision shows the latest seat. Review it before submitting a new decision.

### Import and reconcile the statements

Use the [renewal commands](reference/finance.md#importrenewalreview) as a provider owner. This is a private review of one vendor product, not a customer bill, a margin entry or a change to [subscription entitlements](entitlements.md). It never contacts a supplier, revokes access or cancels a purchase. Use synthetic statements and opaque IDs, not names or credentials.

1. Match one line per purchased seat, including vacancies, to the vendor statement. Name the two company deliveries and the cloud driver. The owner importing the review accepts responsibility for both deliveries for this review. Save the returned `review_id`; use `GetRenewalReview` to check the allocations and current `version`.
2. Check exceptions before proposing any reclaim. In the [April example](../tests/finance/renewal/fixtures.blood), seven seats at 400 minor units cost 2,800. Six are assigned, two to the same person. One of those two was used yesterday; a duplicate alone is not grounds to reclaim. A duty seat is exempt. Missing activity data is **unknown**, not evidence of inactivity.
3. Use `DecideRenewalSeat` to retain a seat or propose reclaiming it. The proposed saving is 400, confirmed saving zero. Check the vendor's usage again after the proposal and submit `RecordRenewalUsage`. New use blocks approval even if you submit the latest version. A fresh unchanged observation permits approval but still confirms **zero**.
4. On or after renewal, match the next statement and remaining seat IDs with `ReconcileRenewalStatement`. If only the approved seat disappeared and the rate stayed fixed, six seats cost 2,400 and the confirmed reduction is 400. A missing seat with no valid approval is an unattributed reduction. Do not count either amount as a supplier payment or add the old estimate to the confirmation.

For a charge of 1,001 minor units and 2:1 core-hours, the exact shares are 667⅓ and 333⅔. Flooring leaves one minor unit. Give it to the larger fractional remainder: **667 + 334 = 1,001**. Unit costs are 333½ and 334 minor units per core-hour. With no activity, **0 + 0 + 1,001 unallocated = 1,001**. Neither delivery has a unit cost.

The [native scenarios](../tests/finance/renewal/) and [bounded model](verification/finance.md) use offline evidence. Verify references, activity and prices against that evidence yourself. A unique reference cannot detect a second copy with different identifiers. The review does not verify a vendor's records or replace the actual renewal process.

## Review usage and the next period

1. In **Periods**, check the earliest unissued month for each currency. For a future estimate, select another month and choose **Preview bill**. A preview includes scheduled changes, activation and already recorded charges. It makes no prediction about unreported consumption.
2. In **Charges**, a provider owner can choose **Add charge**. Set the UTC time the charge occurred and choose **Load effective rates**. Select the subscription active at that time. After any change to the time, reload rates before proceeding.
3. Enter metered units or a one-time unit price in whole minor units. Include a stable source reference unique within the company. **Preview charge** shows the signed-in operator what would post to that month. **Record charge** checks the period and subscription version again and consumes the reference.
4. Return to **Periods**. Check each line and its **Source**. Recurring charges use the [contract's proration policy](subscriptions.md#check-the-amount). The currency code stays visible. An unknown currency scale displays its exact minor units.

For example, February support priced at USD 28.00, one USD 1.00 activation and three inspections at USD 0.07 gives three lines and USD 29.21. Enter `2921` as the total in minor units when comparing to the other system.

## Resolve differences

On an issued bill, select **Correct** on the affected line. Check the service interval, original amount, remaining balance and earlier decisions. Use a positive amount in minor units and a unique reference suitable for customers and accounting staff. The reference appears on the next bill and its exports. Reversing a charge gives a credit. Reversing a credit gives a debit.

Choose an open month after the original bill, through the current UTC month. Approval consumes the amount immediately, including while the next bill is still a draft. A second proposal based on the old balance must be rejected and reviewed again. The [line history](subscriptions.md#reverse-an-issued-line) links each approval to the bill that eventually carried it. An exported bill, its files and receipts stay unchanged.

For compensation beyond the price of the service, choose **Separate goodwill credit or unbilled item**. This also lets you add a debit for an omitted service. **Correct** on a preview opens the same independent options. These proposals do not consume an issued line.

Under **Corrections**, the customer can accept or dispute the proposal. Every debit needs customer acceptance. An independent provider owner can approve an accepted debit or an undisputed credit. The proposer cannot authorize their own correction. The person giving a customer decision cannot also decide as provider. A disputed correction blocks that month’s bill until a finance owner rejects it. Use a new reference for revised terms.

Adjustment reasons are visible to both parties. OpenMSP replaces each token delimited by ASCII controls (bytes 0–32) or Unicode White_Space and containing `@` or a case-insensitive marker from `[subject:`, `{{subject:`, `[pii:` or `{{pii:` with `[redacted]` before saving and in stored or replayed views, independent of the directory; the original delimiter bytes and ordinary punctuation or multibyte text outside those tokens are preserved. Provider views keep authorized actor attribution; customer views omit it. Exported statements omit free-text reasons and actor identities.

When the month ends and every correction is decided, review the first open month's full preview. **Issue bill** freezes that statement. A concurrent change to the reviewed amount or its sources invalidates the preview. Reload before issuing again.

## Compare and transfer

In **Bills**, select the issued period. OpenMSP checks the statement digest, independently adds the signed lines, then rates the original month again from contract revisions and posted evidence. **Compare an external total** also checks a supplied signed total and line count. OpenMSP does not store the external balance.

For example, suppose the statement for USD 29.21 matches its original records. An accounting file reports three lines for USD 29.20. The comparison returns `total_matches: false`, `count_matches: true` and `reconciled: false`. The issued statement stays intact. The discrepancy leaves its credit history visible and the bill eligible for transfer. Investigate the difference before preparing a file.

The archive lists the newest months first. Currencies within a month follow alphabetical order. Use **CSV copy** for a spreadsheet report or **JSON copy** for the complete statement. These customer copies remain available after delivery. They do not reserve a transfer or create a receipt. A provider importing a bill must use **Accounting** and send only the reserved file.

1. Confirm the bill has not been imported. Choose the receiving system by a stable lowercase code and select CSV or JSON. **Prepare transfer** reserves one file after checking its reconciliation. This does not send anything.
2. Download the reserved file. Compare its byte count and SHA-256 to the displayed evidence. Pass the **transfer reference** to the receiving system as its deduplication key. It stays the same across all attempts for this bill. Configure the receiving system to reject a duplicate key before using the workflow.
3. Check the receiving system. Record the receipt reference and the UTC time on that receipt. **Record acceptance** closes the transfer permanently. This acknowledges import only. The receiving system handles payment and settlement.
4. If the system explicitly refused the entire file, **Record rejection** with its receipt and reason. After resolving the problem, prepare a replacement file and use the same transfer reference. The previous download link is no longer valid.
5. If the result is unknown or the system imported only part of the file, leave the transfer pending. Check with the receiving operator before taking further action. Never record a rejection to clear an uncertain outcome.

A pending file can be downloaded again at the same version. An old form cannot overwrite a newer receipt. Each external reference identifies one result per company and system. **Transfer history** keeps the attempt, operator, destination, file digest, outcome and dates. Do not enter credentials, names or private notes into these fields. As with other writes, authorized company auditors can inspect the journal operation, actor, timestamp, record ID and payload hash. The journal does not carry the receipt body.

## Reconcile credits

A negative issued bill represents credit owed to the customer. **Record acceptance** confirms that accounting imported it. The credit remains outstanding until a provider owner records separate evidence of an application or a refund. OpenMSP never sends money, adjusts a bank account or invokes a payment service.

1. Open the issued credit under **Billing → Bills**. Check the amount and source lines, then follow **Credit history**.
2. Match the receipt in the accounting system. If it shows a completed refund, select **Record refund**. For a completed application, select **Choose bill for application**. Match the month, amount and acceptance receipt on the positive statement.
3. Enter the amount in integer minor units, the receipt reference and the time in UTC. Confirm only after verifying the receipt. Accounting references are private. The customer can see amounts, times and the other statement.
4. Keep the same request key on an API retry. If a browser reply is lost, reopen **Credit history** before resubmitting. Never assign a new reference to a receipt that was already recorded. After any balance conflict, check both statements and the external ledger.

A USD 25.00 credit starts with 2,500 minor units outstanding. Applying 1,200 units to an accepted USD 15.00 bill leaves 1,300 outstanding and 300 available for further credits against that bill. A subsequent refund of 1,300 consumes the remainder. Neither statement nor its export changes.

| State | Meaning |
| --- | --- |
| `OUTSTANDING` | A credit with no recorded outcome |
| `PARTIAL` | The recorded receipts use part of the available amount |
| `APPLIED`, `REFUNDED` or `MIXED` | Fully accounted for through applications, refunds or both |
| `AVAILABLE` | A positive bill with no recorded applications |
| `ZERO` | A zero statement with no credit or capacity |

The positive side measures the maximum further credit OpenMSP can associate with that statement. Obtain the actual amount due from accounting. Applications require both accepted statements in the same company, site, currency and accounting system. The time on the external receipt must follow or equal both acceptances. Credits held against an external account without a matching OpenMSP bill require separate accounting reconciliation and stay outstanding here. Never represent those as refunds.

[Read the credit API](reference/finance.md#getsitebillcredit). [Native scenarios](../tests/finance/credits/) cover competing applications, receipt identity, time checks, retries and customer visibility.

## Reconcile delivery margin

After issue, a provider owner can use [GetDeliveryMargin](reference/finance.md#getdeliverymargin) for one company, delivery, closed UTC month and currency. Use the delivery ID, not its display name. The report verifies the issued statement against the same evidence as **Compare**. It never issues a bill, changes a credit or creates an accounting transfer. Only the owner can import, read or [export](reference/finance.md#exportdeliverymargin) these internal figures.

The report uses the accepted assignment and active contract at the last second of the month. An accepted assignment must still cover the same purchase scope and quantity. Later changes, including a release at midnight, do not move the earlier revenue. Multiple purchased items on that delivery count the subscription's lines once. A purchase shared with another delivery needs allocation: its lines are omitted and the report is incomplete. Check `missing_inputs` before using the result. An unknown cost is not zero.

Use [ImportDeliveryMargin](reference/finance.md#importdeliverymargin) to record a complete cost snapshot. For example, suppose the February statement contains 100,000 minor units before a 5,000 credit. Replace the sample IDs with the company and installed delivery from the statement's purchase:

```json
{
  "tenant_id": "acme", "service_id": "delivery-id",
  "billing_period": "2026-02", "currency": "NOK",
  "source_version": 1, "idempotency_key": "feb-costs-1",
  "facts": [
    {"kind":"LABOR","source_reference":"timesheet/22","currency":"NOK","hours_millis":7500,"cost_rate_minor":4000},
    {"kind":"INCLUDED","source_reference":"terms/5","currency":"NOK","hours_millis":6000},
    {"kind":"SUPPLIER_CHARGE","source_reference":"private-invoice/16","currency":"NOK","amount_minor":20000}
  ]
}
```

The 7.5 hours cost 30,000 at the full rate. The 1.5 hours over the allowance are informational: only usage already billed counts as revenue, and it is included in the gross amount. Realized margin is **100,000 − 5,000 − 30,000 − 20,000 = 45,000**. A proposed 2,000 supplier claim leaves that unchanged. Disputed and uncollected amounts also stay separate. After collection, replace the proposal with its collected status and receipt in the next snapshot. The margin is **47,000**, including after an exact retry. Use `import_id` from `history` to check the previous facts and total. Never add revisions together.

When available, the import retains the newest matching renewal decision (by opening time, then ID), revision and option. The comparison uses the planned supplier quantity or the eligible **Keep** forecast. `gross_supplier_margin_minor` subtracts supplier cost from the renewal offer, not labor or other realized costs. The difference is a comparison, not an additional charge. This offline report trusts the supplied timekeeping and collection evidence; it does not infer payment from an approved proposal or contact an external ledger.

## Cut over an existing account

Use a disposable company to compare representative historical periods, including a mid-month change, credit and failed import. Compare counts, totals and source lines before agreeing a first live month with the accounting team. Keep prior system invoice identifiers and map them to their existing imports. Do not import historical bills a second time. OpenMSP cannot independently detect an import performed outside this workflow. Close any partial import with the receiving system before changing over.

For the same lost response, repeat the exact write with its original key. If the transfer has advanced, inspect the [live receipt](reference/finance.md#getsitebilldelivery). Never issue another bill or use a new transfer reference to clear a timeout.

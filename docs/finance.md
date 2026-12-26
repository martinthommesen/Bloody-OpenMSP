# Reconcile and deliver a site bill

For multiple billable readings, [import a meter file](meter-import.md) before closing the month.

Open **Billing** and select the company site. Or follow **Billing periods** on the site. For an API client, see the [finance commands](reference/finance.md) and [billing commands](reference/subscriptions.md). Start with an [active subscription](subscriptions.md). Each site and currency has its own UTC calendar.

| Who | What they can do |
| --- | --- |
| Site billing reader | Inspect charges, preview months, read and reconcile statements, download statement copies and propose corrections. |
| Client or requester with both billing and approval rights | Also accept or dispute a correction on behalf of the customer. |
| Company administrator | Read billing records and propose corrections across the company's active sites. |
| Provider owner | Record charges, decide corrections, issue bills and manage private accounting transfers. |

An operator's site role covers support and viewing only, so operators cannot open Billing. A customer can open the site chooser before receiving access. It stays empty until a site qualifies.

Customers need an active site grant with `VIEW` and `BILLING`. Revoking it blocks further reads and downloads, including old links. Holding `SUBSCRIPTIONS` or belonging to a team does not give billing access. Customer statements omit purchase references, internal reviewers, import destinations and external receipts.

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

Under **Corrections**, the customer can accept or dispute the proposal. Every debit needs customer acceptance. An independent provider owner can approve an accepted debit or an undisputed credit. The proposer cannot authorize their own correction. The person giving a customer decision cannot also decide as provider. Resolve a dispute by rejecting the proposal before proposing revised terms.

When the month ends and every correction is decided, review the first open month's full preview. **Issue bill** freezes that statement. A concurrent change to the reviewed amount or its sources invalidates the preview. Reload before issuing again.

## Compare and transfer

In **Bills**, select the issued period. OpenMSP checks the statement digest, independently adds the signed lines, then rates the original month again from contract revisions and posted evidence. **Compare an external total** also checks a supplied signed total and line count. Comparison reads leave the statement intact and do not store the external balance.

The archive lists the newest months first. Currencies within a month follow alphabetical order. Use **CSV copy** for a spreadsheet report or **JSON copy** for the complete statement. These customer copies remain available after delivery. They do not reserve a transfer or create a receipt. A provider importing a bill must use **Accounting** and send only the reserved file.

1. Confirm the bill has not been imported. Choose the receiving system by a stable lowercase code and select CSV or JSON. **Prepare transfer** reserves one file after checking its reconciliation. This does not send anything.
2. Download the reserved file. Compare its byte count and SHA-256 to the displayed evidence. Pass the **transfer reference** to the receiving system as its deduplication key. It stays the same across all attempts for this bill. Configure the receiving system to reject a duplicate key before using the workflow.
3. Check the receiving system. Record the receipt reference and the UTC time on that receipt. **Record acceptance** closes the transfer permanently. This acknowledges import only. The receiving system handles payment and settlement.
4. If the system explicitly refused the entire file, **Record rejection** with its receipt and reason. After resolving the problem, prepare a replacement file and use the same transfer reference. The previous download link is no longer valid.
5. If the result is unknown or the system imported only part of the file, leave the transfer pending. Check with the receiving operator before taking further action. Never record a rejection to clear an uncertain outcome.

A pending file can be downloaded again at the same version. An old form cannot overwrite a newer receipt. Each external reference identifies one result per company and system. **Transfer history** keeps the attempt, operator, destination, file digest, outcome and dates. Do not enter credentials, names or private notes into these fields. As with other writes, authorized company auditors can inspect the journal operation, actor, timestamp, record ID and payload hash. The journal does not carry the receipt body.

## Cut over an existing account

Use a disposable company to compare representative historical periods, including a mid-month change, credit and failed import. Compare counts, totals and source lines before agreeing a first live month with the accounting team. Keep prior system invoice identifiers and map them to their existing imports. Do not import historical bills a second time. OpenMSP cannot independently detect an import performed outside this workflow. Close any partial import with the receiving system before changing over.

For the same lost response, repeat the exact write with its original key. If the transfer has advanced, inspect the [live receipt](reference/finance.md#getsitebilldelivery). Never issue another bill or use a new transfer reference to clear a timeout.

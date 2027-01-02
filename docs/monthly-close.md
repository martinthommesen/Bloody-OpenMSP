# Close and reconcile a company month

Open **Billing**, then **Monthly close** as the provider owner. Choose one company, a UTC month and a currency. You can issue up to 50 site bills together and compare them with an accounting report. Each bill still belongs to exactly one site. Customers continue to use [site billing](finance.md).

Before you start, post all known [meter readings](meter-import.md), check one-time charges and resolve [corrections](finance.md#resolve-differences). Closing a period permanently freezes it. A correction after issue goes into a later open period.

## Read the site list

The list includes sites with a subscription in the selected currency before the end of the month. Suspended sites only contribute to the suspended count. A suspension hides the group receipt until all its sites are active again. Issued and skipped months stay closed. You can still open and compare statements for the other sites. An inconsistent close record is not used to advertise a skipped month or block independent sites: the affected receipt is refused with `409` and its skipped month is shown as `INVESTIGATE` instead of `SKIPPED` while valid unrelated sites remain reviewable. A missing caller grant remains `403`; a malformed or mismatched internal bill, subscription or charge is a conflict, not a caller denial. Listing and receipt reads never change either site. Narrow by status or change the month. Choose sites individually or use all the sites in one section of the current page. The full-group checkbox covers only the names shown when that page opened. Clear individual boxes first.

An unfiltered page validates close rows only for the sites on that page and the selected month; a status filter evaluates every eligible site so it can return the requested filtered page. Reconciliation validates close rows only for the selected sites and month, while direct receipt reads and retries validate one close row of at most 50 statements. Unrelated historical close rows are not repriced or gap-scanned and there is no fixed row cap; the v25 cost is linear in the relevant close rows, their statements and the scanned contract, charge and adjustment rows.

| Status | Action |
| --- | --- |
| `READY` | The month ended and this is the next period. Review the lines before issuing. |
| `GAP_REVIEW` | Check the cancellation and every month the close would omit. |
| `EARLIER_OPEN` | Review the earliest open month. Resolve its obligations before proceeding. |
| `PENDING` | Decide the outstanding corrections. An undecided proposal must stay out of the bill. |
| `OPEN` | Inspect an estimate and wait until the next UTC month. |
| `DORMANT` | No activity follows the cancellation through this month. No issue is needed. A later adjustment can still enter this interval. |
| `ISSUED` | Open the statement, check its transfer and review any outstanding credit. |
| `SKIPPED` | Open the later close receipt to see who reviewed this interval. |
| `INVESTIGATE` | Check statement and source evidence for this site. Review unaffected sites independently. |

## Handle a cancelled subscription

Suppose the provider cancels support on 15 February and issues the February bill. March has no entries. An approved April goodwill credit for USD 5.00 creates activity again. The April review shows March as an omitted interval. Issuing April closes March permanently without a March statement. If you need an explicit March bill, issue that month individually first.

A gap qualifies only when **all** prior subscriptions at the site in this currency ended by cancellation strictly before the first omitted UTC month. An intervening service start, charge or correction blocks omission. Even a rejected correction must pass through the ordinary monthly review. A zero price, rounding to zero, suspension or renewable expiry cannot establish permanent cancellation.

Every statement in a close receipt must match its site, period, currency and issued statement, and its recorded source digest must match the close evidence as of the selected window. A skipped interval must also match its recorded cancellation time and start at the immediately preceding open period derived from relevant prior issued bills (periods ending no later than the selected window) and the contracted start as of that window; the current statement and later issued bills do not shift historical evidence. Every relevant stored bill must have a valid `billing_period` matching its `period_start` and `period_end` before it advances a close or rejects a gap; a bill in the omitted month rejects even when its forged `period_end` ends at or before the gap start. Omitting required gap fields, shifting `skipped_from`, or having any issued bill inside the purported gap invalidates the whole receipt and its retry. The interval must be a valid dormant gap with no later activity: a forged or unsupported gap, a changed source digest, a mismatched site or currency, or an interval that acquired activity invalidates the whole receipt and its retry. Later legitimate bills and contract history after the window remain readable and do not invalidate the historical receipt. A future row can be ignored before ownership validation only when a valid future `billing_period` independently establishes that it lies after the inspected window; a malformed or unknown `billing_period` for the selected site and currency is not ignored as future and fails closed. Same-tenant future bills still lock earlier periods for mutation and listing, while future wrong-tenant bills with an established future period do not block historical listing or evidence. Future-only subscriptions remain conflicts (409) for a month before their start while an absent subscription remains 404, and future terms do not enter pricing. A malformed close record cannot advertise an unsupported skipped interval or prevent unrelated sites from being reviewed; whole-group issue remains atomic and publishes no site when validation fails.

For example, `2026-02-28T19:00:00-05:00` means exactly 1 March at midnight UTC. Include March in the review. A cancellation one second earlier permits an otherwise empty March interval. Daylight saving changes never move the UTC boundaries. Posting a correction or starting service in the interval after preview invalidates the review.

## Review and issue

1. Select the sites ready for issue and choose **Review selected sites**. Open **Inspect lines** for each statement. Compare each currency amount with your ledger.
2. Confirm the site count and signed total in minor units. For an April credit of `-500` and a second site's charges of `2900`, enter `2` and `2400`. The exact sum must fit a signed 64-bit integer. Split a group that exceeds this range.
3. Confirm any omitted periods separately. Choose **Issue statements**. The server rechecks the sites, approvals, source revisions and totals. If a site changed, refresh the review or select the unaffected sites. A failed close issues nothing.
4. Keep the receipt. It names the operator and records the original statements, selected sites, source revisions by digest and any omitted intervals. If the response is lost, retry with the original key or reopen an issued site's **Close receipt**.

When an earlier period blocks individual issue, **Inspect lines** shows two digests. The proposed statement matches the group review. The individual preview also includes the open-period warning. Use the review token for group issue. A digest alone can never authorize a skipped month.

The group total helps verify the run. Never apply a site's credit against another site's debit. [Transfer each statement](finance.md#compare-and-transfer) and [track any credit](finance.md#reconcile-credits) independently.

## Compare an accounting report

After recording transfer acceptances, select issued statements for one month and currency. Each can come from an individual issue or a group. Choose a UTF-8 CSV from the receiving system with this exact header.

```csv
site_code,bill_id,billing_period,currency,total_minor,line_count,system_code,external_reference,sha256
```

Use one row per statement in any order. Copy the site code, statement ID, signed total in minor units, line count, receiving system code and receipt reference exactly. The last column is the SHA-256 of the **delivered statement file**. It differs from the statement digest and from the digest of the uploaded report. Quote references containing commas. Supply plain integers without separators, a leading plus sign or leading zeros. The limit is 50 rows, 64 KiB per file and 1,024 bytes per field. An initial UTF-8 byte order mark is optional.

Enter the row count and signed amount from an independent control report. Choose **Compare accounting report**. Every selected statement must match an accepted transfer, and the file and control totals must agree. A matching sum alone cannot hide a missing or incorrect bill. The receiving system must map the delivered site ID to the site code shown in Billing.

| Result | Check |
| --- | --- |
| `MATCHED` | All fields agree with the accepted transfer. |
| `MISMATCH` | Check the named fields against the original statement and receipt. |
| `MISSING` | The uploaded report has no row for this selected statement. |
| `DUPLICATE` | A bill ID repeats or the same receiving system reused a receipt reference. |
| `UNACCEPTED` | Verify the receiving system's decision and complete the individual transfer. |

An unexpected row contributes to the unmatched count. The comparison never looks up an unselected bill from the file. It returns the digest of the original upload and leaves all records unchanged. Keep the report in your accounting system. No money moves and no credit clears from this comparison.

For automated clients, start with [ListCompanyBilling](reference/finance.md#listcompanybilling).

# Import billable meter readings

A provider can check a vendor file against the prices in force when the readings occurred, review the resulting month and post all charges together. The source report supplies whole quantities. The customer's subscription supplies the rates.

This local evaluation accepts synthetic data. Only provider owners can import or read a source report. A customer with billing access can see the posted units, unit prices, amounts and charge IDs. The billing view keeps event references, the source batch and the importer private.

## Prepare a report

1. Choose **Billing → Charges → Add charge** at the receiving site. Set the occurrence in UTC and load effective rates. Select a subscription, then open **Prepare a meter file** for its ID, current version, meter codes and units.
2. Export only billable increments for one company site, UTC month and currency. Convert cumulative counters to verified increments upstream. Keep included use, estimates and corrections separate. A plan with an allowance can also have a paid meter. OpenMSP bills the full quantities you submit here.
3. Obtain a row count independently from the source report. If available, record the total expected charges in integer minor units. Keep the original CSV for comparison and retries.

## File format

Use UTF-8, up to 64 KiB with at most 250 readings and this exact header. One leading UTF-8 byte order mark is optional. LF, CRLF and CR can end a record. Quote fields containing commas or quotes and double embedded quotes. Fill every field without surrounding spaces.

```csv
external_charge_ref,subscription_id,expected_version,meter_code,unit,quantity,occurred_at
east-410,REPLACE-WITH-ID,1,traffic,GB,3,2026-02-01T00:00:00Z
east-411,REPLACE-WITH-ID,1,traffic,GB,5,2026-03-01T00:59:59+01:00
```

| Column | What to supply |
| --- | --- |
| `external_charge_ref` | A stable reference for the event. Use it only once in this company across all vendors, subscriptions, sites, files and individual charge entries. Include a source prefix for vendors whose identifiers can overlap. |
| `subscription_id` | ID of a contract at the selected site. A file can contain multiple contracts. |
| `expected_version` | Current subscription version, even for a historical reading. A later change requires review again. |
| `meter_code` | The code on the purchased plan active at the occurrence. |
| `unit` | Exact unit on that meter. Convert quantities upstream if the report uses another unit. |
| `quantity` | Positive whole units written as decimal digits. |
| `occurred_at` | A past or current RFC 3339 timestamp at an exact second. Include the UTC offset. |

**Network example.** At USD 0.07 per GB, the two rows above add USD 0.56. The second reading belongs to February because it occurred at 23:59:59 UTC on February 28. Use source `east-gateway`, batch `traffic-2026-02-a`, row count 2 and expected amount 56. A separate report from vendor `west-carrier` can reuse a batch label. Use a distinct event prefix such as `west-`.

**Cold storage example.** A maintenance contract charges 11 minor units per night visit until February 15 UTC and 19 from midnight on that date. Revision 2 is current. The meter unit contains a comma. These two rows add 71 minor units.

```csv
external_charge_ref,subscription_id,expected_version,meter_code,unit,quantity,occurred_at
depot-1,REPLACE-WITH-ID,2,service,"visit, night",3,2026-02-14T23:59:59Z
depot-2,REPLACE-WITH-ID,2,service,"visit, night",2,2026-02-15T00:00:00Z
```

## Check and post

Open **Billing → Charges → Import usage**. Select the file, enter the source code and batch reference, choose the month and currency, then supply the source row count and optional amount. Use a source code of up to 64 lowercase ASCII letters, digits and internal hyphens. Identify one report with a stable batch reference of up to 150 characters. For larger files, split at complete records with distinct batch references and independent counts.

Choose **Check readings**. Compare the file SHA-256, row count, total, before and after amounts and each contracted rate. The month includes known recurring charges, previously posted items and approved adjustments. Pending corrections stay separate. Confirm the quantities are billable and choose **Post usage** once. Open the receipt to check the time, operator, charge IDs and exact file evidence. Review the [monthly bill](finance.md) before closing the period.

The same checks apply through the [finance commands](reference/finance.md#previewmeterimport). Send the CSV as text in `csv` with the file controls. For example, with the network file above saved as `usage.csv` and the real site ID in `site`, use a [private local store](../README.md#try-a-private-local-database).

```sh
request=$(jq -cn --arg site "$site" --rawfile csv usage.csv '{
  tenant_id:"acme", site_id:$site, source:"east-gateway",
  batch_ref:"traffic-2026-02-a", billing_period:"2026-02", currency:"USD",
  expected_row_count:2, expected_total_minor:56, csv:$csv
}')
review=$(printf '%s\n' "$request" | ./openmsp call PreviewMeterImport -)
printf '%s\n' "$review" | jq '{preview, charges}'
```

After checking the results, use the same operator to submit the exact request with the returned token and a fresh retry key.

```sh
commit=$(printf '%s\n' "$request" | jq -c --arg token "$(printf '%s\n' "$review" | jq -er '.review_token')" \
  '.+{review_token:$token,idempotency_key:"post-east-2026-02-a"}')
printf '%s\n' "$commit" | ./openmsp call ImportMeterUsage -
```

## Recover a report

| Symptom | Next action |
| --- | --- |
| Wrong count, amount, unit, version or period | Check the original report and contract terms. No readings from a rejected batch post. |
| The monthly preview changed | Check for new charges, revisions or corrections. Repeat the preview and review before posting. |
| Lost response | Look under **Import receipts**. API clients can retry the exact body and key. A new key cannot reuse a posted source and batch or an event reference. |
| Incorrect charge already posted | Use a reviewed [correction](finance.md) and retain the original evidence. A closed period stays closed. |

The receipt stores the SHA-256 of the submitted bytes and a digest of the resulting charge records. Original CSV bytes and filenames stay outside the ledger. A source code labels a report provided by an owner. It does not prove the vendor's identity or verify the physical meter. This workflow creates no payment, remote request or allowance deduction.

## Verify the implementation

Start with [CSV decoding](../domains/finance/meters/csv.blood), [subscription pricing](../domains/subscriptions/charges.blood), [review](../domains/finance/meters/review.blood), [receipts](../domains/finance/meters/receipts.blood) and the [workspace](../workspace/components/finance/meters/). The command transaction validates the entire batch before posting the first charge. Run `blood test tests/finance/meters tests/state/finance/meters tests/workspace/finance/meters.blood --engine native` and `blood test tests/meter_numbers.blood --engine vm`. See the [verification bounds](verification.md).

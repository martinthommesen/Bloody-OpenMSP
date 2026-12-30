# Compare an issued bill and its exports

The [bill archive](../../workspace/components/finance/archive.blood) and [download handler](../../workspace/finance/approval.blood) still use v25. The private [record trial](record-commands.md) compares [GetSiteBill](../reference/subscriptions.md#getsitebill) and [ExportSiteBill](../reference/subscriptions.md#exportsitebill) against the same issued statement. Lists, individual line history, reconciliation and delivery stay outside this comparison.

## Check access before selecting the bill

After current company access and consistency checks, the [reader](../../adapters/database/postgres/site_detail.blood) requires an exact `site_id`. A missing or suspended site gives 403. An owner must select one company. Owners and company administrators need only the site and the issued bill.

For a client or requester, use the [ordered site grants](../../adapters/database/postgres/site_grants.blood) for that actor and role. Check `BILLING` at the transaction time. A grant can cover one site or the whole company. Its start is inclusive and its end exclusive. Revocation or expiry of the issuing grant also ends delegated access. Decode each live grant's rights before fetching a later issuer. An earlier invalid grant must keep its original error.

The selection allows 64 grants per actor and role in the company, including expired and revoked grants. At most 64 distinct issuers, one site and one bill bring the upper bound to 130 documents plus one count. The bound excludes common authorization and physical reads of deferred bodies. A missing selection confers no rights. Storage errors propagate.

Operators and provider operators stay outside this private comparison. Their [site rights](../../domains/sites/authority.blood) depend on [onboarding appointments](../../domains/sites/onboarding.blood) for other actors. The subject selection cannot establish that evidence.

After site authorization, the [handler](../../domains/subscriptions/bills.blood) checks allowed fields and trims `bill_id`. A missing bill or one from another site gives 403 even with an invalid export format. Decode the format only after locating the bill. Compare the saved lines, source revisions and consistency position. For each [export](../../domains/subscriptions/export.blood), compare the full content, SHA-256, filename and media type. Preserve CSV line endings. Exclude private accounting references.

## Run the offline checks

From the checkout root with live settings unset, run these selections.

```sh
blood test tests/postgres/bill_detail.blood tests/postgres/finance.blood tests/state/record_bill_detail.blood tests/state/record_commands.blood --engine native
blood test tests/postgres/asset_detail.blood tests/state/record_asset_detail.blood tests/state/record_asset_page.blood --engine native
blood test tests/subscriptions/bills.blood tests/subscriptions/storage.blood tests/finance/corrections/history.blood tests/finance/corrections/export.blood --engine native
```

Require exhaustive `Proved` for [RecordBill](../../tests/state/record_bill_detail.blood) with 768 states and 17,664 generated transitions. Each step changes one input to any value, including its current value.

| Input | Cases |
| --- | --- |
| Reader | Owner, administrator, client, requester |
| View | Statement, JSON, CSV |
| Grant | Direct, company-wide, delegated, revoked parent, expired child, different role, view only, malformed earlier grant |
| Request or bill | Exact, padded bill ID, padded site ID, unexpected field, absent bill, wrong site, suspended site, malformed lines |

The model checks ordered lookups including misses, status, complete agreement with the full handler, unchanged input, stored data, journal position and receipts. It uses frozen examples at one instant. It excludes grant issuance, SQL, encryption, concurrent edits and recovery. The shared grant tests also cover 0, 1, 64 and 65 members and repeated parent IDs.

## Compare on PostgreSQL

Use the [ordinary Linux read controls](postgres-runner.md#check-the-temporary-comparisons) on an empty target. First complete the [financial transfer](../../tests/postgres/finance.blood) with nine receipts and an accepted four-line bill totaling 2,801 minor units. The [bill comparison](../../tests/postgres/bill_detail.blood) reuses that local store, adds another site and two delegations, then revokes one issuer. Pin this new source before staging it in a fresh transaction.

Require 26 complete v25 bill comparisons. Four readers each open the statement and both exports. Two more reads repeat a key with a padded bill ID. The 12 refusals check wrong company, role, grant, site, input and consistency. Compare both owners' records and memberships and all three progress rows before and after.

Before inserting controls, check the [14 site and subscription replies or faults](record-site-detail.md#compare-the-staged-reads) on this same transfer. The client can see prices. The delegate can read the bill but cannot inspect the subscription. Recheck both owners and progress.

Then insert two bill controls under fresh IDs. Six calls check that access and input errors precede a wrong-owner record, that selecting it gives 409 even with a bad format, and that an unexpected saved line field fails both the statement and CSV export. Recheck the changed fixture image and progress. Run the three contract controls and repeat the checks. Close without committing, require an empty target on a fresh connection and verify the source pin again. Timing runs omit this second comparison.

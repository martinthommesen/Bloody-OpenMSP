# Compare site rights and subscription terms

A customer can see the charges on an issued bill and still lack access to the subscription record. The [service orders workspace](../../workspace/service_orders.blood) reads current site rights before showing [subscription details](../../workspace/components/service_orders/subscriptions.blood). Both requests still use v25. This [private comparison](record-commands.md) checks the two commands independently. A previous site reply grants no authority on the next request.

## Check the selection order

Use an owner with an explicit company, a company administrator, a client or a requester. The private selector excludes operators and provider operators because it cannot determine [onboarding appointments](../../domains/sites/onboarding.blood) from one person's grants. Other subscription commands, site lists and the complete workspace page are outside this comparison.

After company, authorization and consistency checks, the [reader](../../adapters/database/postgres/site_detail.blood) checks allowed fields and trims `site_id`. An absent site gives 403. Check the command-specific results below.

- [GetSite](../reference/organization.md#getsite) requires `VIEW`. The [site handler](../../domains/sites/records.blood) preserves rights in order. Owners and administrators can inspect a suspended site and see its department IDs. Customers receive no department IDs.
- [GetSubscription](../reference/subscriptions.md#getsubscription) requires an active site and `SUBSCRIPTIONS`. Check optional `at` as an exact second before trimming `subscription_id`. Without `at`, use the transaction clock. Read one `commercial_subscription` and return 403 for a missing contract or a different site. The [saved history](../../domains/subscriptions/history.blood) supplies prices and quantities. Use the latest revision at an equal instant and exclude the term's end. Preserve the current record version, plan revision and any external order reference.

Owners and administrators need one site and at most one contract. On an active site, customers also need the [ordered grants](../../adapters/database/postgres/site_grants.blood) for their exact actor and role. The [domain decision](../../domains/sites/authority.blood) skips inactive children. Check each required issuer once, and validate each live grant's rights before loading a later issuer. An earlier malformed grant must keep its own error. A required missing issuer gives 404. Storage failures propagate.

The upper bound is one subject count, up to 64 grants including expired and revoked rows, up to 64 distinct issuers and the site. That means 129 documents for a site and 130 with a contract or [issued bill](record-bill-detail.md). This excludes common authorization and physical reads of deferred bodies.

## Run the offline checks

From the checkout root with live settings unset, run the following selections.

```sh
blood test tests/postgres/site_detail.blood tests/postgres/bill_detail.blood tests/state/record_site_detail.blood tests/state/record_bill_detail.blood tests/state/record_commands.blood --engine native
blood test tests/sites/company.blood tests/sites/access.blood tests/subscriptions/lifecycle.blood tests/state/commercial_access.blood --engine native
```

Require exhaustive `Proved` for [RecordSite](../../tests/state/record_site_detail.blood) with 400 states and 8,400 generated transitions. Each action sets one dimension to any of its values, including the current value.

| Dimension | Values |
| --- | --- |
| Reader | Owner, administrator, client, requester |
| Request | Site, subscription |
| Grant | Absent, view only, billing, subscriptions, company-wide, delegated, revoked issuer, expired child, different role, malformed earlier grant |
| Input or site | Exact, padded IDs, unexpected field, absent site, suspended site |

Compare ordered lookups, status, projected fields and complete replies or faults with full execution. Check unchanged input, selected records, directory, journal position and receipts. The model uses frozen rows at a fixed instant. It excludes login, SQL, encryption, concurrent changes and recovery.

The [native scenarios](../../tests/postgres/site_detail.blood) check the exact start and end of delegated grants, two children sharing an issuer, role changes, a missing issuer and a later invalid right. They also check same-second contract changes, expiry, an absent contract and empty saved history.

## Compare the staged reads

Use the [ordinary Linux read controls](postgres-runner.md#check-the-temporary-comparisons) on a fresh target. Reuse the [15-receipt source](../../tests/postgres/bill_detail.blood) after the 26 bill comparisons and before inserting any synthetic faults. Require 14 more complete comparisons.

- Four readers inspect the site. An owner repeats a keyed contract read, an administrator supplies padded IDs and a client checks the second before the contract starts. Require eight successes with the original consistency position.
- Check six faults for the billing-only delegate, a revoked issuer, another site's contract, fractional time with no contract ID, a foreign company and a stale consistency request. Compare both owners' records and memberships and the three progress rows before and after.

After the bill controls, insert a new contract with a mismatched tenant under a fresh address. The billing-only reader still gets 403. The client supplying an invalid time gets 400. Only a valid authorized request reaches the storage conflict at 409. Compare both owner images after the insert and again after the three calls. Recheck progress. Close without commit, check for an empty target on a new connection and verify the original v25 pin. Timing runs omit this comparison.

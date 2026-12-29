# Reconcile allowance use and statement exports

Use the [commercial fixture](../../adapters/qualification/commerce.blood) to run two commands from the [workload schedule](workloads.md). An owner consumes a service minute. A tenant auditor downloads a signed usage statement. Keep three records distinct. The subscription ledger tracks minutes, the site bill prices two licenses, and the tenant statement records operational counters.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/state/qualification/commerce.blood --engine native
blood test tests/qualification/commerce.blood
```

## Prepare each customer

1. In the package's `openmsp` namespace, select a [plan](workloads.md#select-the-load) and a fresh disposable store. Choose the scheduled start in UTC epoch seconds. Begin and finish setup in the start month, at or before that instant. The previous UTC month must exist. The entire 1–24 hour schedule must fit before the next reset. Its exclusive end may equal that reset.
2. Call `install_workload_company(path,secret,p,customer,start)?` and then `install_workload_commerce(path,secret,p,customer,start)?`. Retain the returned `WorkloadCommerce` as `book` for that customer and run. Use the same setup order and source data in both placements. Setup commits one command at a time. If it fails, preserve the partial store for diagnosis and select a fresh one for the next trial.
3. Check the controls below before accepting the fixture. The administrator registers a dedicated service desk site. The owner previews the plan, supplies the review token and starts a two-license subscription at the beginning of the previous month. The owner [issues the first bill](../reference/subscriptions.md#issuesitebill) against the reviewed digest and leaves the current one open.

| Control | Previous UTC month | Current UTC month |
| --- | --- | --- |
| Site bill in NOK minor units | Two monthly fees of 999 plus two activation fees of 100 total 2,198 | Two monthly fees of 999 total 1,998 |
| Allowance | Historical balance for that month | 21,600 minutes initially, 10,800 per license |
| Tenant statement | First signed revision for the elapsed month | First signed revision at setup, frozen for the trial |

Only the site bill closes. A tenant administrator [generates each statement](../reference/evidence.md#generatetenantusagestatement). The auditor [verifies its signature and digest](../reference/evidence.md#verifyusagestatementsignature). The fixture computes the expected file checksum from the verified fields and counter order. Adding another revision changes the monthly download. Keep these snapshots fixed.

At each size, at most 21,600 provider slots reach one customer in 24 hours. Divide the 24-hour interactive offer count by 400, multiply by the 20 provider positions per block and round up after dividing by the customer count. Only three positions per block consume minutes. This bounds the fixture allowance independently of placement.

## Execute and confirm a slot

1. Resolve `workload_commerce_call(p,slot,book)?` for the exact scheduled slot. Keep the original call until the outcome is settled. At the scheduled instant, pass its `who`, `op` and `input` to [run_command](../../adapters/database/transactions.blood). Preserve the monotonic microsecond clock for [attempt accounting](outcomes.md#record-one-trial). The business clock checks events in whole UTC seconds.
2. For [RecordEntitlementUsage](../reference/subscriptions.md#recordentitlementusage), serialize that subscription's writes through confirmation. Each request carries the reviewed subscription, term, usage version, reset, unique reference and retry key. A lost response requires the [same principal, key and body](../commands.md#retry-a-command). A stale version or reset needs investigation. Preserve the original offer and any delay.
3. For [ExportTenantUsageStatements](../reference/evidence.md#exporttenantusagestatements), alternate previous and current months on successive ten-minute cycles, beginning with the previous month. Supply the period and tenant without a retry key. The expected single-row file includes the header, counters and signed revision.
4. Call `confirm_workload_commerce(path,secret,p,slot,mut book,reply)?` once for the logical outcome. The owner checks the stored event and current allowance through fresh queries before advancing the local version. The auditor checks the download metadata and both reported and computed checksums. Pass the resulting `.Verified(1)` or `.Verified(0)` to [record_trial](outcomes.md#choose-the-final-evidence). Keep the cost of verification reads. If confirmation fails, retain the attempt history, withhold success credit and reconcile the store before sending another write.

## What the checks establish

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Commercial offers](../../tests/state/qualification/commerce.blood) | Small, distributed, one hour, seed 42. Choose interactive index 69 or export index 0 or 1. Seven observations cover direct success, replay after serializing the partition, substituted role or customer, changed due time, changed reply and missing evidence. The 21 states and 210 transitions check slot selection, credit, unchanged local usage on rejection and absence of duplicate writes. | Other customers and slots, the setup transactions, storage, real clocks, parallel writers and throughput |

The [behavior tests](../../tests/qualification/commerce.blood) use the database adapter with a simulated disk and clock. They exercise prior and current billing controls, a lost response, two distinct usage revisions, stale and unauthorized attempts, exact downloads and altered evidence. The January 2027 example starts one second after setup. The first two allowance offers arrive 13,988,945 and 39,024,714 µs after that start. Separate checks cover leap February, the exact reset boundary and generated trial start times. This small fixture establishes no measured capacity or deployment recovery guarantee.

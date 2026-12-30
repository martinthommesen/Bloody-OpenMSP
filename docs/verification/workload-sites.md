# Run scheduled inventory commands

Use the [site fixture](../../adapters/qualification/site.blood) to turn [scheduled offers](workloads.md) into commands against an isolated synthetic store. The workload keeps the [equipment, node and link generator](inventory-workloads.md) fixed across placements. These are in-package Blood helpers. They do not expose a new endpoint or measure service capacity.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/qualification/site_prefix.blood --engine native
blood test tests/state/qualification/site_prefix.blood --engine native
blood test tests/qualification/site.blood --engine native
blood test tests/state/qualification/site.blood --engine native
blood test tests/qualification/site_result.blood --engine native
blood test tests/state/qualification/site_result.blood --engine native
```

## Prepare the selected company

1. Start with a disposable store, its synthetic key and a plan from `workload_plan`. For the first test use Small, distributed placement, two hours, seed 42 and a simulated UTC start of 1,800,000,000 seconds since the Unix epoch. Call `install_workload_company(path,secret,plan,customer,start)?` before installing sites.
2. Call `install_workload_site(path,secret,plan,customer,number)?` for each selected site. Store its returned `WorkloadSite` by customer and zero-based site number. Keep the registered site in `site_row`. Each site has 20 purchased units, 80 configuration items and the tier's directed links. The administrator registers the site, reviews the order and registers its inventory connector. The worker supplies that binding and version on the original assertion batch and subsequent updates.
3. Setup commits one command at a time. If interrupted, retry against the same isolated store before starting the workload. The installer reads back the registered site and connector, checks each received unit against its generated serial, manufacturer, model, SKU, tag and price, then compares all 20 IDs in scheduled order with the original receipt. The order returned by [ListAssets](../reference/assets.md#listassets) cannot change the selected equipment. Stop on a mismatch. Use a fresh store for a new trial.
4. Load all five sites in a region before evaluating a cross-site traversal. Each tenth link crosses a site boundary. Check endpoint coverage using the [inventory checks](inventory-workloads.md) before drawing conclusions about impact. A single installed site suffices to exercise command dispatch and cannot establish regional completeness.

## Pause before the first observations

Use `prepare_workload_site(path,secret,plan,customer,number)?` when a trial needs the registered site, received equipment and verified connector before collecting observations. The returned `PendingWorkloadSite` holds the generated site and the saved identifiers. Preparation issues no assertion command. Retrying it on a populated store leaves earlier observations in place.

For each site, build `initial_workload_assertions(ready)?` and send that exact request to [IngestAssertions](../reference/context.md#ingestassertions) as `workload_principal(plan,customer,.Worker)?`. Keep the same collector, company, connector revision and retry key if the reply is lost. A Reference region has five separate batches of 380 assertions, each with 80 nodes and 300 links.

Pass the confirmed reply for that request to `accept_workload_site(move ready,reply)?`. It consumes the pending site, checks the accepted count and returns the fingerprinted `WorkloadSite`. Equal counts cannot identify which batch produced a reply. Keep each reply paired with its own request. A missing or malformed count fails with 400 and a different count fails with 409. Neither error undoes a committed command.

## Resolve an offer

Use `workload_site_number(plan,offer)?` to select the fixture. An asset index selects site `index/20`. A node index selects `index/80`. Company lists and imports use site 0 as their fixture. For an unchanged inspection, check the binding and record the inspection without a command.

Pass the fixture to `workload_site_call(plan,offer,site)?` for a read or refresh. The builder checks the entire scheduled slot and the installed inventory. Dispatch the returned principal, operation and input together through [run_command](../../adapters/database/transactions.blood).

| Offer | Evidence to check |
| --- | --- |
| [GetAsset](../reference/assets.md#getasset) and ListAssets | The operator reads the exact imported unit at its registered site or the first page of 20 assets at site 0. Compare site, serial and manufacturer. |
| [GetNode](../reference/context.md#getnode) and ListNodes | The operator requests the generated node URI or the first page of 20 nodes across the company. Check freshness and tenant. |
| [GetServiceSubgraph](../reference/context.md#getservicesubgraph) and GetBlastRadius | The scheduled operator or owner requests the exact root or target in that company. Check the returned root, matched targets, stale flags and unresolved count. |
| [IngestAssertions](../reference/context.md#ingestassertions) | Each scheduled change refreshes one node through the original connector. Check the accepted count and its projected maintenance group, `refresh-0` in the first hour. |
| [ImportAssetPurchase](../reference/assets.md#importassetpurchase) | Call `prepare_workload_purchase(path,secret,plan,offer,site)?` before dispatch. Each hourly offer has a new order reference, 20 distinct serials and its own review by the scheduled administrator. Verify the receipt and units after commit. |

Keep the prepared call for every retry. Generating another preview after a committed import would encounter an existing purchase. Keep review tokens and credentials out of reports. Account for setup and review separately from [scheduled outcomes](workloads.md).

## Check a result

For an unchanged inventory slot call `workload_site_inspection(plan,offer,site,at_us)?` at the actual inspection time in microseconds since trial start. Record `Inspected(at_us)` with no attempts. The inspection checks the in-memory site, purchase, ordered asset IDs, connector revision and assertion count against the fingerprint retained at setup. Missing, repeated or swapped IDs invalidate the fixture. An early inspection or a slot requiring a command cannot earn this result. This check makes no database read and cannot establish that the store still matches the fixture.

For a command, stop timing the attempt when its reply arrives. Then call [confirm_workload_site](../../adapters/qualification/site_result.blood) with `path,secret,plan,offer,site,call,reply`. Account for its one comparison read as verification overhead. It checks the scheduled principal and input before dispatching any read. Keep the exact dispatched import call paired with its reply. The purchase command authenticates the review token during execution. The comparison checks the order and acquisition evidence. A receipt alone cannot establish which token was sent.

| Measured command | Independent check |
| --- | --- |
| Equipment read | Repeat the authorized read at the same store epoch and journal position. The asset ID, purchase and generated serial must match the requested position. Asset pages can mix original units with hourly imports. |
| Node or graph read | Repeat the authorized read at the same epoch and position. Check identity and freshness. A refresh label must match an offer for that company, node and hour. An unchanged group remains possible if the refresh was dropped. Check the root and each returned link against the inventory. For impact, also check matched targets and service identities. A source must be present. A target can be absent only at an unrepresented site in a partial fixture. Link checks examine at most one region of 400 nodes and 3,000 links. |
| IngestAssertions | A company operator uses [GetNode](../reference/context.md#getnode) to check the exact fresh projection, including the scheduled maintenance group. The original worker retains its ingestion role. |
| ImportAssetPurchase | The administrator uses [GetAssetPurchase](../reference/assets.md#getassetpurchase) to reconcile the order and receipt. Check all 20 reported units against the stored acquisition evidence and the scheduled equipment. |

Record `Verified(0)` for a confirmed read and `Verified(1)` for one confirmed refresh or purchase. Attach a replay to the original offer once. A newer journal position yields `Unresolved`, even for an unrelated write. A different epoch, older position or mismatched evidence yields `Incorrect`. A failed comparison read propagates its fault. Give no credit in these cases.

## What the checks establish

The [SitePrefix model](../../tests/state/qualification/site_prefix.blood) requires a nonempty exhaustive `Proved` result with 15 states and 90 transitions. One Small site needs 280 assertions, one Reference site needs 380 and one Stress site needs 680. Each step chooses the next site or supplies an exact count, one fewer, one more, a missing count or a numeric string. The model checks the request keys, connector version, ordered asset IDs, fingerprint and unchanged reply. Only the exact count can bind the site. It excludes storage, dispatch and concurrent changes.

The [interruption test](../../tests/qualification/site_prefix.blood) opens the prepared Reference site before any observations exist. The ordinary installer resumes setup. The original collector then replays the same batch and tries a changed connector version under the same key. The replay and refusal must both leave the saved store unchanged.

The [SiteOffer model](../../tests/state/qualification/site.blood) requires a nonempty exhaustive `Proved` result with 60 states and 420 edges. Ten fixed offers cover six operator reads, two owner traversals, a worker refresh and the administrator's purchase input before review. Each has six conditions, comprising a valid offer, wrong role, changed target, exhausted index, foreign company or different site. Actions advance the offer or select any condition. Each state checks acceptance or refusal, unchanged site data and the correctly bound request after correction.

The [native scenarios](../../tests/qualification/site.blood) use a disposable database with a simulated clock to check repeated setup, read-only storage, stale connector rejection, projection changes, invalid purchase approval, committed retries and a second hourly review. A cold-storage purchase exercises reordered and damaged asset bindings. The finite model excludes database execution of the generated calls, purchase review, other schedules and interleavings. These tests do not establish full regional reachability, production authority, timing or throughput.

The [SiteResult model](../../tests/state/qualification/site_result.blood) requires a nonempty exhaustive `Proved` result for 84 states and 672 transitions. Small, seed 42, one hour and site 0 supply ten commands and two unchanged inspections. Seven observations cover the correct result, changed actor, company, content, timing, epoch and substituted evidence. Actions advance the case or replace the observation. The model captures real commands once. It checks substitutions including another unit at the same site, an unscheduled refresh, missing graph nodes and a duplicate unit in a matching receipt. Both copies of a read can contain the same error.

The [native scenario](../../tests/qualification/site_result.blood) dispatches a real read of unit 17 and rejects it for unit 16. It also checks missing, duplicated and swapped bindings, exact replay and unchanged storage after confirmation. These checks exclude other schedules, concurrent execution, traversal completeness, deliberate forgery of the in-memory fixture and throughput.

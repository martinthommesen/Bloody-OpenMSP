# Prepare inventory for a workload

Use the [inventory generator](../../adapters/qualification/inventory.blood) with a [workload schedule](workloads.md) to prepare the same customers, equipment and dependencies for both placements. It generates one record, link or site at a time. The [command inputs](../../adapters/qualification/inventory_inputs.blood) have no storage or network effects. Use an isolated synthetic installation to exercise the commands.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

```sh
blood test tests/state/qualification/inventory.blood --engine native
blood test tests/qualification/inventory.blood
blood test tests/qualification/survey.blood tests/state/qualification/survey.blood --engine native
```

## Stream a tier

In this package's `openmsp` namespace, call `workload_plan(.Reference,.Distributed,1,42)?`. Read `inventory_census(plan)` to get the expected counts below. Each site contributes 20 commercial assets and 80 configuration items (CIs). Count each identity once. Neither assertion history nor the separate operational graph adds to those counts.

| Size | Customers | Sites per customer | Total assets | Total CIs | Directed links |
| --- | ---: | ---: | ---: | ---: | ---: |
| Small | 1 | 30 | 600 | 2,400 | 6,000 |
| Medium | 30 | 100 | 60,000 | 240,000 | 900,000 |
| Reference | 300 | 300 | 1,800,000 | 7,200,000 | 27,000,000 |
| Stress | 1,000 | 500 | 10,000,000 | 40,000,000 | 300,000,000 |

1. Iterate over `0..census.customers` and, within each customer, `0..census.sites_per_customer`. Call `inventory_site(plan,customer,number)`. Drop the site and request bodies when finished. Keep the durable binding between logical identities and actual command results separately.
2. Read `inventory_asset(site,i)` over `0..20`, `inventory_node(site,i)` over `0..80` and `inventory_edge(site,i)` over `0..site.edge_count`. Invalid indices return `.None`. An absent item inside the expected range fails preparation.
3. Use `workload_tenant(customer)` for the company slug. The range `tenant-000` through `tenant-999` keeps generated identifiers the same length when demand changes companies. For a scheduled `Asset(n)`, select site `n/20` and local index `n%20`. For a `Node(n)` use `n/80` and `n%80`. Edges use company-wide node indices at both ends. A serial and `ci_uri` associate equipment with a separate CI. They establish no operational binding.
4. Keep the dataset seed fixed across trials. It defaults to 20261229. To override it, call `inventory_site(plan,customer,number,seed)`. The generator takes the first two bytes of SHA-256 of the UTF-8 text `inventory/20261229/site/93` for site 93, for example. It reads the bytes in big-endian order to choose maintenance groups and link positions. Changing the schedule seed, duration or placement leaves the inventory unchanged.

Sites alternate between managed connectivity and cold storage. Within each site 40 equipment or endpoint nodes depend on 24 supporting resources. Supporting resources reference the first group. Twelve resource-facing services use the supporting resources. Four customer-facing services use the two preceding groups. The four outgoing degrees are 1, 2, 6, 10 for Small, 1, 4, 8, 17 for Medium and Reference, and 2, 8, 16, 34 for Stress. Every tenth link reaches a different site in the same five-site region. Check all endpoints after loading the region.

For the isolation comparison, every company gets the same business, equipment models and directed links at each site index. Owner IDs, serials, asset tags and URIs remain distinct. Varying the topology by company can change traversal work just by moving a request. Treat heterogeneous customers as a separate experiment.

Reproduce the control with Reference, one hour, schedule seed 42 and the default dataset. Interactive index 118 requests `GetBlastRadius` for CI 7,566 at 118,075 µs. The [regression test](../../tests/qualification/inventory.blood) loads sites 90 through 94 for customers 13 and 46, then queries each as that company's operator. Both results contain 113 nodes, 341 edges and 19 affected customer-facing services. Service 7,276 is six hops away and must appear. Service 7,278 is seven hops away and must stay outside the result. The check sorts the result rows and compares their contents after replacing only the tenant slug.

## Check a complete generated inventory

The [survey](../../adapters/qualification/survey.blood) enumerates the actual generated assets, CIs and directed links at the default dataset seed. It checks company and site identity, link direction, layer and relationship, repeated endpoints and the cross-site count. It needs no keys or store. The survey measures generator coverage. To exercise storage or measure capacity, [load and verify the companies](#load-and-verify-one-company) and run the [scheduled commands](workloads.md).

From the checkout root in Bash or Zsh, use an unused output name in `bin`. In PowerShell, create the directory if needed and use `.\bin\inventory-survey.exe` for the output and executable paths.

```sh
mkdir -p bin
blood build openmsp.qualification.main -o bin/inventory-survey
./bin/inventory-survey small
./bin/inventory-survey medium
./bin/inventory-survey reference
./bin/inventory-survey stress
```

Each invocation writes one JSON report. Expect `assets`, `nodes` and `edges` to match the table and `remote_edges` to equal one tenth of `edges`. For Small, expect 600 assets, 2,400 CIs, 6,000 links and 600 remote links. Check the exit status before accepting any output.

To repeat just two customers, run `./bin/inventory-survey reference 150 2`. The first number is a zero-based customer index and the second is a positive count. Compare the two entries in `owners` with the same customers in the full report. Each customer's `content_id` covers its ordered site registrations, selected equipment fields, node assertions and directed endpoint pairs. The report's `content_id` is SHA-256 of the compact JSON array of those customer digests in order. A range has its own digest. The survey retains the current site's inputs, one customer's site digests and the output summaries.

### Reproduce the survey results

Compare the counts above and the complete `content_id` for each tier. The following single runs used dataset seed `20261229` and schedule seed `42` on 29 December 2026. They measured generation and checks, including process startup and JSON output. The generator discarded each site after processing. No records were installed and no service requests were timed.

| Tier | Wall seconds | CPU seconds | Report content ID |
| --- | ---: | ---: | --- |
| Small | 0.208 | 0.039 | `3241b8e9416fa13b4e49cda307ad22efe6c79ef3a2403797629b508d72cef9b4` |
| Medium | 12.266 | 2.165 | `edfdd4dd5713ed79acaeaa044f9811ea690791a39690a15c6d898cdd1f88906c` |
| Reference | 753.511 | 97.055 | `f3f674e0af10f5c2d0651a011ee58e74b49e11670dc2ca9d304ca659627cceb5` |
| Stress | 2,894.518 | 499.095 | `b19b739f2bae10d31580f0442e8a5aca76eb98aa3662d74d4b83184c217ee2d6` |

Repeat Small and compare the entire report. For each other tier run two-customer ranges at index zero, the midpoint and two before the end. All nine ranges matched the corresponding customer entries. An independent check recomputed each report digest from the ordered customer digests and verified the totals and unique customer digests.

The [generator](../../adapters/qualification/survey.blood) ran with Blood 0.0.23 and the [locked dependencies](../../package.lock). The trial used revision `629ebdaa5b149b5d066866538343183e908314fa` before integration. To check the source independently of that commit, run `git rev-parse HEAD:adapters/qualification` at the introduction of the survey. Expect tree `a763aa2f10a0dec071c9b5400650f5cf97fbec07`.

The trial ran on Linux 6.18.64, x86-64 AMD EPYC 9V74. It shared a four-CPU quota and 16 GiB memory limit with other builds. The process ran at niceness 10 with three eligible CPUs. A monotonic clock measured elapsed time. Child resource usage supplied user plus system CPU time. Peak child RSS was 11,648 KiB for each full invocation and can include the launcher. Caches were left warm after a Small smoke check. Use the identifiers for repeatability. Host contention and a single observation per tier limit timing comparisons.

## Load and verify one company

Use a current administrator for setup in the selected active company. Keep a separate retry key per write. Check returned tenant and site IDs, quantities, purchase totals, projected URIs and directed endpoints before accepting the fixture.

1. Send `inventory_site_registration(site)` to [RegisterSite](../reference/organization.md#registersite). Keep the returned `site.id`. The code `site-0` is a local label.
2. Pass that ID to `inventory_site_purchase(site,id)?`. Use a clock on or after 6 January 2025 at 10:00 UTC for this delivery. Send the body to [PreviewAssetPurchase](../reference/assets.md#previewassetpurchase). Check the preview and attach its `review_token` to the unchanged business input for [ImportAssetPurchase](../reference/assets.md#importassetpurchase). Bind returned IDs by manufacturer and serial, then check [GetAsset](../reference/assets.md#getasset). The four lines contain five received units each. The [purchase rules](../../domains/assets/order.blood) limit orders to 256 units and the supplied lines or CSV to 256 KiB.
3. Send `inventory_assertions(site)?` to [IngestAssertions](../reference/context.md#ingestassertions). The [handler](../../domains/assertions.blood) accepts 1 to 1,000 assertions per request. Batches contain 80 nodes and 200, 300 or 600 edges. Each assertion has a 48-hour freshness interval from receipt. Inspect [GetNode](../reference/context.md#getnode) and the projected graph.
4. For scheduled worker updates, [register the connector](../reference/delivery.md#registerconnectorbinding) before initial ingestion. Supply its current `connector_binding_id` and `connector_binding_version` on both the initial batch and later updates. Manual assertions have higher priority than connector assertions. To update just one selected CI, submit its revised `inventory_node_assertion(node)` in the array with that same binding. Missing authority or a stale binding must fail.

Evaluate `inventory_service_graph(site)` separately with [fresh observations](../topology.md#supply-evidence). Its delivery requires at least one of two paths and an independent power resource. Those four operational nodes have their own IDs. The assertion graph may contain cycles. Feeding it to the [operational graph validator](../../domains/topology/validation.blood) would change the meaning of the workload.

## Account for bytes

The [size check](../../tests/qualification/inventory.blood) compares compact JSON for customer 0, site 0 and the default dataset seed. It uses `site-1` as a six-byte stand-in for the returned site ID. Registration takes 90 bytes, the purchase preview input 2,301, the first node assertion 386, the first directed edge 251 and the operational graph 591. The assertion request takes 79,638 bytes for Small, 105,963 for Medium and Reference, and 184,830 for Stress.

For each real run record `body.ordered().len()` after binding actual IDs, credentials by reference, review tokens and retry keys. Keep only byte counts. These examples exclude transport framing, replies, persisted rows, encryption, journals and indexes. Record any desired payload-size distribution separately and check it against observed sizes before making a capacity claim.

## What the checks establish

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Directed inventory links](../../tests/state/qualification/inventory.blood) | Advance one edge, switch between first and last sites, or change tier. At the default dataset seed, 2,808 states and 8,424 transitions compare the first and last companies' equipment, node assertions and directed endpoints. Check the source degree, relationship, distinct eligible targets, company and region, every tenth link crossing sites, exhaustion and restart. | Interior sites, other customers and seeds, request processing, persistence, concurrency and scale |
| [Survey checks](../../tests/state/qualification/survey.blood) | For Reference customer 1, site 93, examine four link positions with correct, duplicate, foreign, misplaced, wrong-region, wrong-layer and wrong-relationship evidence. Require 28 states and 224 transitions. Refusal leaves the set intact for correction. [Scenarios](../../tests/qualification/survey.blood) cover argument bounds, deterministic Small output and distinct link inputs. | Other inputs, storage, actual traversal, throughput and operating cost |

The [behavior tests](../../tests/qualification/inventory.blood) cover census bounds, generated schedule lookups, purchase review and retry, a foreign edge after a valid assertion, connector refresh and service failure and recovery. They use in-memory transactions. No full tier is provisioned or timed by these checks.

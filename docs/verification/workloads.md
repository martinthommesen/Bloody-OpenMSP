# Reproduce a workload schedule

Compare the same demand spread across many customers and concentrated on three. The [schedule](../../adapters/qualification/workloads.blood) produces typed offers without a clock, credentials, database, network or event log. Its rates describe demand. [Run the mixed pilot](workload-pilot.md) to compare those offers with verified outcomes in a disposable local store. The serial pilot cannot measure isolation under contention.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Run the finite model and [behavior tests](../../tests/qualification/workloads.blood) from the checkout root. Let Blood select the engine for the generated cases.

```sh
blood test tests/state/qualification/workloads.blood --engine native
blood test tests/qualification/workloads.blood
```

## Select the load

From a Blood file in this package's `openmsp` namespace, call `workload_plan(.Reference,.Distributed,1,42)?` for a one-hour schedule with seed 42. Use `workload_offers(plan,lane)` and `workload_slot(plan,lane,i)` to read the schedule. Change only the placement to `.Concentrated` for its pair. Supply 1 to 24 whole hours and a `u64` seed. Small has one customer and rejects concentration.

| Size | Customers | Inventory per customer | Total directed edges | Interactive offers/s | Monitors per customer × measures | Sample interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Small | 1 | 3,000 | 6,000 | 5 | 300 × 4 | 60 s |
| Medium | 30 | 10,000 | 900,000 | 100 | 1,000 × 4 | 60 s |
| Reference | 300 | 30,000 | 27,000,000 | 1,000 | 3,000 × 4 | 60 s |
| Stress | 1,000 | 50,000 | 300,000,000 | 5,000 | 10,000 × 6 | 30 s |

Use the [inventory generator](inventory-workloads.md) to prepare the corresponding assets, nodes and relationships one site at a time. Before dispatch, bind each customer and its zero-based target indices to real fixture records in that company. Stop on missing bindings. Never substitute another tenant or broaden a role to make a request succeed.

## Replay an offer

For each lane, read `workload_slot(plan,lane,i)` from zero up to `workload_offers(plan,lane)` exclusive. Later indices return `.None`. For a mixed run use the [schedule cursor](../../adapters/qualification/schedule.blood).

1. Start with `workload_cursor(plan)`. It holds one pending offer per lane. `next_offer(cursor)` returns the earliest `due_us`, breaking ties in `WorkloadLane.values()` order. An empty result means every lane has finished.
2. Add the offset in microseconds to the trial's monotonic start. Preserve that scheduled time even when an earlier command takes longer than expected.
3. After handing off the offer or recording a drop, call `retire_offer(mut cursor,slot)?` once. Include unchanged inventory inspections. A different slot or a second handoff returns a conflict and leaves every pending offer intact. A retry keeps its original slot and does not move the cursor.

The pair `(lane,index)` identifies one offer within a schedule. Record the source revision, size, seed, hours and placement with each run. Re-reading an index gives the same offer. Each period divides into equal time slots rounded down to microseconds. An indexed SplitMix64 draw selects a time within each slot. Use the draws only for synthetic scheduling. For the example above, interactive index 0 is an operator reading asset 3,646 at 413 µs. Customer 69 in the distributed trial becomes customer 237 in its concentrated pair.

Use real authorization, versions and [retry rules](../commands.md#retry-a-command). Keep retries attached to the original offer. Count separate attempts and verify the actual result before crediting a completion. An expired assignment must still fail, including on retry.

## Compare placement

Each group of 400 interactive offers has a seeded starting position and takes steps of 73 around the group. This visits every position once. In each set of 20 positions, nine read details, five read pages or history, two traverse the graph and four request writes.

- Twenty provider offers rotate through the customer population in both trials. [Assigned operators](../administration.md#assign-a-provider-operator) read the directory, their support access or work items. Use their actual assignments and supply a customer for tenant-scoped calls. An owner handles the graph, swarm and write offers. For a directory list the customer identifies the fixture context only.
- Twenty quiet offers rotate through the same 10% of customers in both trials. In Small these slots join ordinary traffic.
- The remaining 360 rotate evenly through the other customers. In the concentrated trial three of these customers receive 80 offers each. The remaining 120 rotate over the rest. Overlapping provider and background work counts separately.

The paired slots keep their operation, role, target index and due time. Customer lists rotate from a seeded starting point. This first schedule uses evenly spaced slots with jitter and fixed quotas. It does not model a fully shuffled arrival order, synchronized bursts, fault injection or clustered sessions. Compare those separately.

Prepare one team per site and 90 days of history with one prior ticket per ten inventory records. Keep the first fifth of tickets editable and the rest closed. The first fifth of editable tickets represents the most recent seven days. Each 400 offers includes 60 ticket detail reads. Exactly 48 select that recent group and 12 select the remaining history. At Reference the recent indices are 0–119, editable indices 0–599 and all prior tickets 0–2,999. The generator selects indices. The runner must prepare and verify these records.

## Execute with the scheduled authority

Use an authenticated principal with the exact role on the offer. Bind tenant roles to `workload_tenant(customer)`, assigned operators to `_provider` and owners to `*`. Supply the target `tenant_id` on tenant-scoped calls. For directory reads, [list only authorized tenants](../reference/organization.md#listauthorizedtenants) or request the specified tenant. A role label grants no access. An in-package harness can pass the verified principal to [run_command](../../adapters/database/transactions.blood). The [local CLI call](../../adapters/console.blood) always selects an owner, so it cannot exercise a role mix.

Each block of 400 interactive offers includes the following 80 writes. Prepare the same review inputs, allowance, linked records and opt-in counts in both trials. Keep each paired offer's role and actor assignment fixed.

| Writes | Acting principal and required target |
| ---: | --- |
| 40 | A requester [creates an incident](../reference/workspace.md#createworkitem) without setting assignment or policy. |
| 24 | An operator [edits](../reference/workspace.md#updateworkitem) the selected active ticket at its reviewed version. |
| 8 | An administrator toggles one responder's lead status on the [selected team](../reference/organization.md#setteammember) at the current version. |
| 4 | A separate administrator [votes](../reference/automation.md#decideapprovalrequest) on an eligible pending request with its version, payload digest and reason. Exclude the requester, proposer, editors and previous voters. |
| 3 | A provider owner [records usage](../reference/subscriptions.md#recordentitlementusage) on the selected site's subscription. Supply the reviewed subscription, term, usage and reset values, available units, a company-unique usage reference and a retry key. |
| 1 | A provider owner [broadcasts](../reference/incidents.md#broadcastswarmupdate) reviewed public text from a prepared master incident. Check the opted-in children and each outcome. |

Bind company-level inputs by offer ID. For these writes retain the original actor, body and idempotency key for an exact retry. Verify the intended durable effect once. For [monitor frames](../reference/performance.md#recordmonitorframe) and [delivery claims](../reference/delivery.md#claimdelivery) omit the key and follow the worker-specific recovery rules. Never replace a failed actor with an owner.

## Prepare and verify the offers

For the [mixed pilot](workload-pilot.md), the runner prepares the [shared dataset](workload-dataset.md). For a custom harness, start with the [companies, principals and assignments](workload-authority.md). Prepare each fixture in a disposable encrypted store. Keep setup operations separate from measured commands. In particular, [approval reviews](workload-approval.md) expire after 900 seconds. Prepare each within its voting window.

| To exercise | Prepare and check |
| --- | --- |
| Ticket reads, creations and edits | [Ninety days of ticket history](workload-history.md) and the exact revision or page |
| Provider reads | [Assigned companies, support access and swarm membership](workload-observer.md) |
| Team edits and provider broadcasts | [Lead changes](workload-teams.md) and [each affected incident](workload-swarm.md), including children that opted out |
| Approval and broadcast outcomes | [Check the resulting access and the intended recipients](workload-collaboration.md) |
| Usage and statement exports | [Purchased terms, available units and the saved statement](workload-commerce.md) |
| Inventory and incoming purchases | [Sites, equipment, dependency links and purchase reviews](workload-sites.md) |
| Monitoring and history | [Equipment bindings, monitor profiles and complete frames](workload-telemetry.md) |
| Alarm integration and worker progress | [Prepare a subscription](workload-delivery.md), then [confirm each claim, completion and remaining backlog](workload-worker.md) |

[Match measured replies to the original offers](workload-dispatch.md). Use the [outcome rules](outcomes.md) to account for every operation, including missed work, then [read the mixed report](workload-report.md). A harness with multiple workers can [reserve capacity by class and company](workload-admission.md). The serial pilot uses one loop and does not exercise that admission policy.

Run `blood test tests/qualification` and `blood test tests/state/qualification --engine native` from the checkout root to check individual offers and their outcomes.

## Keep background work fixed

Every customer receives the following work in both trials.

| Lane | Demand per customer |
| --- | --- |
| Inventory | Inspect every inventory record once an hour. Two configuration items per site issue `IngestAssertions`. Other inspections have no command. |
| Telemetry | Offer one `RecordMonitorFrame` per group of up to 128 monitors each sample interval. The last group contains exactly the remaining monitors. |
| Integration and Worker | Ingest one alarm per minute and offer one delivery claim every five seconds. A claim alone gives no credit for delivery. |
| Export and Import | Export usage statements every ten minutes and submit one asset purchase import per hour with its prepared review. |
| History | Read one monitor's performance history each minute. |

Reference therefore offers 2,500 inspections, 50 changed records, 120 frames and 60,000 measurement points per second on average. Inspection count includes changes. Point count includes all measures in each frame.

## What the checks establish

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Interactive schedule](../../tests/state/qualification/workloads.blood) | Advance through the first 400 positions or switch placement at the same index. Reference, one hour and seed 42 give 800 states and 1,600 transitions. Check customer and target bounds, route access by role, the release interval, deterministic replay, paired operations and unchanged quiet and provider offers. Reject the first index past the schedule. | Other seeds and positions, other sizes, background work, actual grants, request bodies, execution, storage and throughput |
| [Mixed release order](../../tests/state/qualification/schedule.blood) | For Small, one hour and seed 42, check the first 19 releases and a separate queue holding only the last offer of each lane. Advance, reject or restart each sequence. Require 29 states and 87 transitions. Check exact order, stale and duplicate refusals, recovery after refusal and exhaustion. [Native cases](../../tests/qualification/schedule.blood) check all 22,027 offers, simultaneous releases and paired demand. | Real clocks, pacing, scheduler persistence, completion order and throughput |

The behavior tests check all four demand budgets, a complete small inventory sweep, frame tails, paired rotations, ticket locality, write quotas, schedule limits and a generated sample of adjacent offers. They exercise reads before and after assignment expiry, representative administrator and owner writes, independent review and exact replay through the in-memory command boundary. They do not provision the full history, run a service or measure capacity. Retain the Blood replay token for a failing generated case.

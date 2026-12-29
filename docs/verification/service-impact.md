# Verify service impact on tickets and actions

[GetBlastRadius](../reference/context.md#getblastradius), [ticket creation](../../domains/work.blood) and [action review](../../domains/actions/impact.blood) follow the same [six-hop search](../../domains/topology.blood). Starting from the canonical targets, it follows `DEPENDS_ON` and `REALIZED_BY` in reverse. A service can be a target at distance zero. If any shortest route is stale, the service carries that warning.

Tickets keep the reached service IDs in discovery order. Action policy sorts the selected service evidence by URI and checks unresolved and stale targets separately. The staff graph and [local discovery](../../domains/actions/dispatch.blood) retain the reached nodes and all edges between reached URIs. Workers receive a limited action view. [GetServiceSubgraph](../reference/context.md#getservicesubgraph) searches both ways and returns only nodes and edges.

## Run the checks

Run the [scenarios](../../tests/service_impact.blood), [store checks](../../tests/service_impact_storage.blood) and [models](../../tests/state/service_impact.blood) from the checkout root.

```sh
blood test tests/service_impact.blood --engine native
blood test tests/service_impact_storage.blood --engine native
blood test tests/state/service_impact.blood --engine native
```

Require exhaustive `Proved` results for both models.

| Model | States | Generated edges | Scope |
| --- | ---: | ---: | --- |
| `ServiceWalk` | 64 | 512 | Four choices of targets crossed with root expiry, branch expiry, reversed recording order and damaged evidence |
| `ServiceDepth` | 8 | 64 | A number with no surrounding array or with 121 through 127 nested arrays in a service property |

`ServiceWalk` uses a cycle and two equally short paths to one production service. Try a resource, a service, a repeated missing target or a mix of an alias, its canonical target and repeated missing input. Compare the ticket's service IDs, graph evidence, production quorum and review reasons. Local discovery must retain the same graph as the staff read. A malformed assertion must fail every path without changing the source. Each switch can be reversed.

`ServiceDepth` checks the projected property before using it. It decodes the enclosing records and compares the property in both node lists, the returned service and the saved policy with an independently constructed array. If a record would exceed 128 levels, both graph reads and [pinning the decision](../../domains/actions/authorization.blood) must fail with 400. The action stays unchanged. In every case the ticket still receives the service ID and policy still requires client sign-off. The model also checks whether the complete graph fits inside a stored discovery action.

## Check the storage boundary

The first two rows apply to isolated records. The last two include the outer `Partition` and `rows` objects in the [v25 store](../../adapters/database/partitions.blood).

| Value enclosing the number | Levels outside its arrays | Most arrays that fit | First rejection |
| --- | ---: | ---: | ---: |
| Graph, nodes, node, properties | 4 | 124 | 125 |
| Action, policy, services, service | 4 | 124 | 125 |
| Stored action or approval with that policy | 6 | 122 | 123 |
| Stored action with the full graph | 7 | 121 | 122 |

The store checks use a simulated filesystem with real [command transactions](../../adapters/database/transactions.blood) and [partition sealing](../../kernel/encryption.blood). At both storage boundaries the staff graph remains readable. A targeted discovery claim with an oversized note must return 400 and leave the action ready. A worker proposal with oversized policy evidence must fail at sealing. Compare both file bytes and the [verified snapshot](../../adapters/database/verification.blood) after each refusal.

Reduce the nesting by one level and repeat the claim or keyed proposal. Reopen the action and check the complete graph or both copies of the policy. A second claim must find no work. Replaying the proposal must preserve the single receipt and the snapshot. The separate in-memory scenarios also check an amendment refusal and retry.

These bounds apply to these record shapes and the worker's limited proposal receipt. Other response wrappers, delivery payloads and different storage layouts need their own checks. The scenarios exclude host disk failures, concurrent writers and remote dispatch.

## Check progress when one lookup cannot finish

Run both checks from the checkout root.

```sh
blood test tests/tools/discovery_queue.blood tests/state/discovery_queue.blood --engine native
```

The [poll model](../../tests/state/discovery_queue.blood) requires a nonempty exhaustive `Proved` result over 12 states and 60 transitions. Vary the depth of two resource observations independently, then request the first action, the second action or the next eligible one. A targeted claim for an unrepresentable graph must fail with 400 and leave the tenant and directory unchanged. A queue poll must report the skipped lookups, preserve each skipped action and complete the first eligible lookup. When both are blocked, the poll must leave the tenant unchanged.

The [worker scenario](../../tests/tools/discovery_queue.blood) runs a single round with a blocked lookup, a second action and a due monitor. Check the saved actions and collection result, poll again while blocked, then correct the observation. Only the outstanding lookup should complete. The test uses a simulated filesystem, clock and provider. These checks exclude concurrent workers, remote delivery and process restarts.

## Interpret the allocation checks

With two nodes carrying 8,192-byte notes and one dependency, each of ticket enrichment and policy inspection must allocate fewer bytes than building a full impact response. A separate check requires no extra allocations for plain context when its one root changes from a resource-facing service to a customer-facing service with the same length layer name.

These comparisons use deltas of Blood's cumulative heap counters on a loaded transaction. They include projection and traversal. They exclude transport, storage and transaction setup. The search still projects tenant evidence and scans edges by depth. The checks establish neither a latency target nor a memory bound for other graphs.

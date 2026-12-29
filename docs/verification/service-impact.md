# Verify service impact on tickets and actions

[GetBlastRadius](../reference/context.md#getblastradius), [ticket creation](../../domains/work.blood) and [action review](../../domains/actions/impact.blood) follow the same [six-hop search](../../domains/topology.blood). Starting from the canonical targets, it follows `DEPENDS_ON` and `REALIZED_BY` in reverse. A service can be a target at distance zero. If any shortest route is stale, the service carries that warning.

Tickets keep the reached service IDs in discovery order. Action policy sorts the selected service evidence by URI and checks unresolved and stale targets separately. The staff graph and [local discovery](../../domains/actions/dispatch.blood) retain the reached nodes and all edges between reached URIs. Workers receive a limited action view. [GetServiceSubgraph](../reference/context.md#getservicesubgraph) searches both ways and returns only nodes and edges.

## Run the checks

Run the [scenarios](../../tests/service_impact.blood) and [models](../../tests/state/service_impact.blood) from the checkout root.

```sh
blood test tests/service_impact.blood --engine native
blood test tests/state/service_impact.blood --engine native
```

Require exhaustive `Proved` results for both models.

| Model | States | Generated edges | Scope |
| --- | ---: | ---: | --- |
| `ServiceWalk` | 64 | 512 | Four choices of targets crossed with root expiry, branch expiry, reversed recording order and damaged evidence |
| `ServiceDepth` | 5 | 25 | A service property containing a number wrapped in 0, 124, 125, 126 or 127 arrays |

`ServiceWalk` uses a cycle and two equally short paths to one production service. Try a resource, a service, a repeated missing target or a mix of an alias, its canonical target and repeated missing input. Compare the actual ticket IDs, graph evidence, production quorum and review reasons. A malformed assertion must stop all three paths without changing the source. Each switch can be reversed.

`ServiceDepth` checks the projected property before using it. The graph adds four levels around the property through its node list, node and properties object. The action also adds four through the policy, service list and service. At a total depth of 128, both must keep the full evidence. Beyond that, both graph reads and [pinning the decision](../../domains/actions/authorization.blood) must fail with 400. The action stays unchanged. In every case the ticket still receives the service ID and policy still requires client sign-off.

The scenarios exercise proposal, amendment and local claim failures, compare the unchanged tenant and directory, then retry after a shallower observation. A deeply nested note can block a graph even if the authorized service fields still match. The checks cover the graph and action records themselves. Outer envelopes such as the [sealed partition](../../tests/state/record_depth.blood) have their own depth checks.

## Interpret the allocation checks

With two nodes carrying 8,192-byte notes and one dependency, each of ticket enrichment and policy inspection must allocate fewer bytes than building a full impact response. A separate check requires no extra allocations for plain context when its one root changes from a resource-facing service to a customer-facing service with the same length layer name.

These comparisons use deltas of Blood's cumulative heap counters on a loaded transaction. They include projection and traversal. They exclude transport, storage and transaction setup. The search still projects tenant evidence and scans edges by depth. The checks establish neither a latency target nor a memory bound for other graphs.

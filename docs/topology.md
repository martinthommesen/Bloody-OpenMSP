# Evaluate service dependencies

A branch depends on a power supply and at least one of two access routes. Both routes use the same carrier. If one route fails, the other can still serve the branch. If the carrier fails, neither route can carry traffic. A cold store using just the same power supply keeps working. The [service scenarios](../tests/topology/service.blood) exercise both outcomes.

The Blood module `openmsp.topology` evaluates a single company's directed dependency graph at a supplied instant. The [existing topology reader](../domains/topology.blood) follows assertions to find related entities. Reachability alone cannot decide whether a backup meets a service's minimum. Thresholds count distinct declared members. If a contract requires physically independent routes, check that requirement separately against the accepted topology. Keep physical adjacency, cable loops and termination points in their own inventory, consistent with [RFC 8345](https://www.rfc-editor.org/rfc/rfc8345#section-3). Only include directed service requirements in the evaluation.

Use the [service map](service-map.md) to store definitions and evaluate them against monitored equipment. The rest of this guide describes the underlying Blood evaluator.

To compare what two enrolled endpoints report, use [observed connections](observed-links.md). Review the findings before changing service dependencies.

## Build the graph

Use the [input types](../domains/topology/input.blood). A `Graph` has a `company_id` and `nodes`. Each node has a unique `id`, matching `company_id`, a `kind` of `SERVICE` or `RESOURCE` and zero or more named `requirements`. All requirements of a node apply. Each requirement names distinct members and the `minimum` count needed to serve. List a dependency once in a group. Reuse it in other groups or services when the equipment really is shared.

```json
{
  "company_id": "acme-north",
  "nodes": [
    {
      "company_id": "acme-north",
      "id": "branch",
      "kind": "SERVICE",
      "requirements": [
        {"name": "links", "minimum": 1, "members": ["a", "b"]},
        {"name": "power", "minimum": 1, "members": ["ups"]}
      ]
    },
    {"company_id": "acme-north", "id": "a", "kind": "RESOURCE"},
    {"company_id": "acme-north", "id": "b", "kind": "RESOURCE"},
    {"company_id": "acme-north", "id": "ups", "kind": "RESOURCE"}
  ]
}
```

Call `validate(graph)` before accepting a definition. A `Problem` carries a typed `reason`, with `node_id` and `requirement` when available. Validation checks every connected component. A missing member, a cycle or a minimum outside 1 through the number of members rejects the definition.

## Supply evidence

Call `evaluate(graph, observations, now)` with a current authorized view. The evaluator validates the graph again. Every leaf needs exactly one `Observation`. Internal nodes may have one direct reading too. Resolve competing sources before evaluation. Supply unique evidence IDs, the same company and whole Unix seconds for every time. An observation at `now` is valid. A future observation or an empty or reversed interval rejects the evaluation. At `valid_until` the reading becomes unknown. Its original value remains available for investigation.

If the collector cannot measure a required node, provide an explicit `UNKNOWN` observation with the evidence reference and interval for that gap. A missing row rejects the evaluation. For the graph above, try these readings at second 90.

```json
[
  {"company_id":"acme-north","node_id":"a","evidence_id":"read/a","observed_at":80,"valid_until":120,"signal":"HEALTHY"},
  {"company_id":"acme-north","node_id":"b","evidence_id":"read/b","observed_at":80,"valid_until":120,"signal":"FAILED"},
  {"company_id":"acme-north","node_id":"ups","evidence_id":"read/ups","observed_at":80,"valid_until":120,"signal":"HEALTHY"}
]
```

Expect `report.nodes.get("branch")` to contain `REDUNDANCY_LOST`, with `a` supporting the links requirement, `b` explaining its lost reserve and `ups` supporting power. Recovery is blocked. Change the links minimum to two and the same evidence proves failure.

## Interpret the result

[Each node](../domains/topology/results.blood) retains its direct observation, a flag for its own expiry, evaluated requirements, oldest measurement and earliest expiry across its entire dependency tree. The evaluator considers both the best and worst capacity still supported by the evidence. Unknown inputs can range from healthy to failed. For a minimum of two, the second best member sets capacity. Combine all required groups and the direct reading by taking the lowest capacity. The two bounds propagate separately through each layer.

| Status | Meaning |
| --- | --- |
| `UNAFFECTED` | Every observation in the dependency tree is fresh and healthy. |
| `REDUNDANCY_LOST` | Healthy capacity is certain, but a dependency is degraded or unconfirmed. |
| `UNKNOWN` | Feasible capacities disagree. The evaluation cannot establish one service outcome. |
| `IMPAIRED` | Service can operate, but normal capacity is insufficient even in the best case. |
| `FAILED` | Even the best case cannot serve this node. |

Follow each requirement's `guaranteed` witness to the member IDs. A healthy result needs just the minimum supporting members. Failure needs enough limiting members to rule out every working quorum. Impairment needs both. The evaluator favors members that show both facts and breaks ties by ID. If the bounds differ, inspect `possible` as well. For lost redundancy, `reduced_by` gives one affected member.

Use `dependent_services` for reverse lookup. It lists every other service that needs this node directly or indirectly, once per service. Check each service’s own status before concluding that customers have lost service. A backup can keep the service online.

Follow `root_candidates` to the deepest relevant observations along each contributing branch. An internal reading stays visible when downstream evidence explains the same outcome. A direct failure still counts if the only downstream fault affected an otherwise sufficient backup. Candidate IDs are distinct, including when paths converge. See `shared_dependencies` for nodes reachable by two or more routes, even while healthy. [Symptoms and causes](https://sre.google/sre-book/monitoring-distributed-systems/) can differ. These candidates guide investigation. They do not establish external causality.

## Check recovery at commit time

1. Recheck company and site authority, service revision and entitlement in the committing transaction. Build an authorized graph and trusted evidence for that point in time.
2. Call `evaluate` again with that transaction's clock. Reject any evaluation error.
3. Call `can_recover(report, node_id, after)` with the incident cutoff. Every relevant observation must be fresh, healthy and **strictly newer** than the cutoff. This includes all alternates and any direct service reading. Unrelated nodes cannot prevent recovery once the graph and evidence have passed validation.
4. Apply any remaining sign-off and case rules before committing. A positive result establishes the evidence condition only.

The report's eligibility index is private. The caller can project node results, but a decoded or edited projection cannot issue a recovery decision. Never accept an evaluated status from a client. An internal report can reveal other sites, resource IDs and evidence. Check [service boundaries](adr/0003-service-boundaries.md) before returning fields to a customer. This pure module performs no authorization, cross-company projection, persistence, network calls or case creation.

## Bounds and verification

IDs and names must fit [one exact line](../kernel/identifier.blood) of 1–256 UTF-8 bytes without outer whitespace. Comparisons preserve case and punctuation. Requirement names are unique within a node. The [validator](../domains/topology/validation.blood) enforces both local and company limits.

| Scope | Limit |
| --- | --- |
| Graph | 4,096 nodes and up to one observation per node |
| Direct requirements | 512 groups and 2,048 membership entries per node, 8,192 groups and 32,768 entries overall |
| Upstream dependencies | 255 distinct other nodes per node and 131,072 ordered pairs across the graph |

For example, two services using one power supply contribute two pairs. Each service counts the power supply once even if two routes reach it. The [path calculation](../domains/topology/paths.blood) counts indirect and backup dependencies too. Admission and evaluation both check these limits. A large fan-out at one supplier can fit when a long chain or densely connected graph of the same size would exceed an explanation budget.

The evaluator processes dependencies first. Two Blood bit sets per node mark everything reachable and everything reachable more than once. Reverse lookup visits the set bits in service ID order. For V nodes, E membership entries, W = ⌈V/64⌉ and P distinct upstream pairs, this part takes O((V + E) × W + P) word operations before sorting and O(V × W + P) storage. It never lists individual paths.

```sh
blood test tests/topology tests/state/topology tests/topology.blood --engine native
blood test tests/state/observation_sources.blood tests/state/assertion_validity.blood --engine native
```

| Model | Scope |
| --- | --- |
| [Quorums](../tests/state/topology/quorum.blood) | 192 states and 2,880 edges. All three thresholds and all four signals for each of three members. Compare capacity, witnesses and recovery against every healthy or failed completion of unknown inputs. |
| [Dependency shapes](../tests/state/topology/shapes.blood) | 256 states and 2,560 edges. All 64 directed graphs on three nodes without self-links, with no failure or a failure at any one node. Check cycle rejection, impact, reverse lookup, shared paths and candidate identity. |
| [Shared routes](../tests/state/topology/shared.blood) | 512 states and 8,704 edges. Both route thresholds and four signal values at each of two internal routes, their common carrier and an independent power supply. Compare service impact with every completion of uncertain measurements. |
| [Path membership](../tests/state/topology/words.blood) | 96 states and 960 edges cover direct, repeated and indirect routes across bit-set word boundaries, with both node orders and a healthy or failed supplier. |
| [Input validation](../tests/state/topology/admission.blood) | 30 states and 900 edges. Check malformed identities, membership, ownership, evidence, limits, timing and unchanged input. |
| [Recovery](../tests/state/topology/recovery.blood) | 64 states and 768 edges. Four positions, four signal values and four timing conditions, including exact expiry and cutoff equality. |

The [boundary tests](../tests/topology/limits.blood) exercise a 256-node graph with many paths to a single observation. The [scale tests](../tests/topology/scale.blood) check the company limits and 2,047 branches with two common suppliers. Run `blood bench tests/topology/scale.blood` to compare pure evaluation at 127 and 2,047 branches. The benchmark excludes storage, rendering and telemetry collection. The proofs cover the stated finite spaces. They exclude arbitrary large graphs, changes during storage transactions, external source accuracy and customer authorization.

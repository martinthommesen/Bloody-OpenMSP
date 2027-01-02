# Verify service impact on tickets and actions

[GetBlastRadius](../reference/context.md#getblastradius), [ticket creation](../../domains/work/commands.blood) and [action review](../../domains/actions/impact.blood) follow the same [six-hop search](../../domains/topology/commands.blood). Starting from the canonical targets, it follows `DEPENDS_ON` and `REALIZED_BY` in reverse. A service can be a target at distance zero. If any shortest route is stale, the service carries that warning.

Tickets keep the reached service IDs in discovery order. Action policy sorts the selected service evidence by URI and checks unresolved and stale targets separately. The staff graph and [local discovery](../../domains/actions/dispatch.blood) retain the reached nodes and all edges between reached URIs. Workers receive a limited action view. [GetServiceSubgraph](../reference/context.md#getservicesubgraph) searches both ways and returns only nodes and edges.

## Bound intake and stored envelopes

Service attributes are embedded in projected nodes, graph responses, action policies, action and approval rows and saved approval replies, and stored local-discovery graphs. [Assertion intake](../../domains/assertions/commands.blood) applies the shared [document limits](../../kernel/document_limits.blood) with six enclosing levels reserved. The input counter counts the root object, each field value and array element, including the scalar leaf; the default depth of 16 leaves 10 levels for `attributes_json`. An object with eight nested arrays in a property (object, eight arrays and scalar) is accepted; one more is rejected. A rejected batch changes no evidence, journal, receipt or store bytes, and a corrected submission can reuse the same idempotency key.

The Blood decoder and storage depth guard count containers only, not scalars. A stored `attributes_json` object with `n` nested arrays has `n + 1` containers: up to 127 nested arrays parse, and 128 fail. A missing `attributes_json` remains empty attributes; a present value that cannot decode rejects projected reads and proposals instead of silently dropping environment, sign-off or service fields. The complete stored and returned envelopes are counted consistently:

| Representation | Enclosing containers before the nested arrays | Maximum `n` |
| --- | ---: | ---: |
| Raw stored `attributes_json` object | 1 | 127 |
| `GetNode` response (root object containing `node` containing `properties`) | 3 | 125 |
| `ListNodes` response (root object containing `nodes` containing `node` containing `properties`) | 4 | 124 |
| `CorrelateRecentChanges` response (root object containing `changes` containing `detail`) | 3 | 125 |
| Blast-radius or context response graph | 4 | 124 |
| Stored local-discovery graph in an action | 7 | 121 |
| Action or approval row policy | 6 | 122 |
| Saved `DecideApprovalRequest` receipt policy | 8 | 120 |

A policy is the `policy` field of an action or approval row in `Partition.rows`. A saved vote or amendment receipt stores it under `approval` in `result` of its `Receipt` in `Partition.receipts`. `pin_payload` reserves five containers before the standalone policy object so every stored policy, action, approval and receipt fits within 128 containers. The intake reserve of six counted levels matches that `n + 8` stored receipt envelope. The accepted depth survives persistence and reopening. `GetNode`, `ListNodes`, `CorrelateRecentChanges`, `GetBlastRadius`, `GetServiceSubgraph` and saved policies use the same typed bounded JSON helper and keep the exact attribute type and value. Projected node reads refuse with 400 only when the requested node, a row selected by the `ListNodes` filter/page, or a returned change exceeds its complete response envelope; shallow rows remain readable while an unselected or hidden row is deep. Present malformed or undecodable historical attributes still fail projection closed. Reads never rewrite valid stored v25 bytes. Production services enter `all_production_cfs_uris` and require client sign-off when configured; staging services remain in the authorized service list without entering the production quorum or forcing client sign-off.

## Run the checks

Run the [scenarios](../../tests/service_impact.blood) and [models](../../tests/state/service_impact.blood) from the checkout root.

```sh
blood test tests/service_impact.blood tests/state/service_impact.blood --engine native
blood test tests/topology.blood tests/incidents/correlation.blood --engine native
blood test tests/assertion_retirement.blood tests/state/assertion_retirement.blood tests/state/assertion_source.blood --engine native
```

Require exhaustive `Proved` results for these four models.

| Model | States | Generated edges | Scope |
| --- | ---: | ---: | --- |
| `ImpactDepth` | 9 | 81 | Depths 0, 119, 120, 121, 124, 125, 126, 127 and 128 nested arrays in production and staging service properties and change-event details, covering projected node reads, correlation, graph reads, policy pinning, stored action/approval and receipt envelopes, and undecodable raw attributes |
| `ImpactIntake` | 8 | 32 | Accepted and one-past intake depth, with or without a staging service and with or without reopening the partition |
| `DiscoveryPoll` | 12 | 60 | Two local discovery lookups, each at 0 or 122 nested arrays (one past the stored action graph envelope), with the next, first or second action requested |
| [OrphanRetirement](../../tests/state/assertion_retirement.blood) | 48 | 528 | Four roles, original or next assertion ID, and six states: live binding, disabled binding or deleted binding with a current, expired, superseded or retired observation |

`ImpactDepth` checks the projected property before using it. It decodes the enclosing records and compares the property in both node lists, the returned service and the saved policy with an independently constructed array. At parseable depths `GetNode` and `CorrelateRecentChanges` fail with 400 when `n + 3 > 128`, and `ListNodes` fails when `n + 4 > 128`; a shallow requested node, filtered `ListNodes` page and unrelated correlation still succeed when another projected row is deep. Both graph reads and mutation inspection fail with 400 when `n + 4 > 128`. This includes `notes`, which does not enter the policy. Where the graph fits, [pinning the decision](../../domains/actions/authorization.blood) fails with 400 when a copied policy property makes `n + 8 > 128`, leaving the action unchanged. When pinning succeeds, the model places the action, approval and a `DecideApprovalRequest` receipt in a partition, seals and decrypts it with the production storage guard and compares the exact policy in all three. At `n = 128` the raw attributes cannot decode: projection, impact, node reads, correlation, graph reads and policy inspection fail with 400 and the partition stays unchanged. At every parseable depth the ticket still receives both service IDs. Where inspection succeeds, only the production service requires client sign-off.

`ImpactIntake` submits a service batch through the command boundary. At eight nested arrays it accepts the complete set and checks the graph preview and policy before and after a partition reload, with or without the staging service. At one more level it requires 400, unchanged partitions and no receipt, then accepts the corrected batch with the same idempotency key. The nonproduction control toggles only staging presence; the production quorum and sign-off stay the same.

`DiscoveryPoll` checks that a targeted claim for an unrepresentable graph fails with 400 and leaves the tenant and directory unchanged. A queue poll reports skipped lookups, preserves each skipped action and completes the first eligible lookup. When both are blocked, the poll leaves the tenant unchanged.

## Check failure and correction

Test the traversal control on a shallow graph separately from deep evidence. The native `subgraph traversal` case compares omission with zero and eight with the largest unsigned integer. It rejects a string, null, Boolean, negative, fraction, object and array before projection and verifies that a requester still fails the staff check first.

With 124 arrays in `notes`, an approved mutation can still receive a lease. With 125, the staff preview fails and the claim cancels the action without changing its vote or issuing a lease. Local discovery has a separate check for its stored graph. Invalid JSON, an array, null, a string, a Boolean and a number each block projection, preview and proposal until a corrected observation arrives from the same source.

The [retirement cases](../../tests/assertion_retirement.blood) exercise [deleted-source recovery](../reference/context.md#recover-a-node-after-connector-deletion). An authorized caller can retire exactly the selected current observation. The model checks refusal without changes and exact replay after a partition reload. The host test closes and reopens an encrypted SQLite store, checks RPC access, one new journal entry and one receipt, and verifies the original observation is still readable. Other sources and future observations remain independent.

The [scenarios](../../tests/service_impact.blood) cover near-depth HTTP ingestion, persistence, reopen and unchanged store bytes on reads; atomic rejection of a too-deep batch and corrected key replay; production and nonproduction preview, proposal, approval, encrypted reload and dispatch; exact policy bytes in action, approval and saved vote receipts at the 120-array stored envelope; rejection one past that envelope with corrected key reuse; parseable historical arrays retaining ticket service IDs while undecodable historical rows reject impact; historical projected node reads at ordinary and earlier boundaries and `n = 125..127` with response decode, encrypted reopen, scoped shallow reads and unchanged state; `n = 128` unparseable refusal; historical deep evidence refusing proposals and amendments without charge or approval; unavailable impact cancelling a ready dispatch; and local discovery refusal leaving the ready action unchanged. Each refusal is followed by a corrected observation and a successful retry or fresh proposal.

Historical observations written before intake enforcement are simulated by inserting assertion rows directly, bypassing the new intake bound. They still must not produce a partial graph, drop a service, authorize an action or return a lease. The storage depth guard remains the final check for any unmodeled envelope; these checks include projected node reads, action, approval and saved receipt sealing and exclude concurrent writers, remote dispatch, process restarts and arbitrary graphs.

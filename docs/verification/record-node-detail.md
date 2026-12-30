# Compare a node lookup with the source

[GetNode](../reference/context.md#getnode) returns one current node for a staff member in the selected company. Run the [scenarios](../../tests/postgres/node_detail.blood) and [state check](../../tests/state/record_node_detail.blood) from the checkout root.

```sh
blood test tests/postgres/node_detail.blood
blood test tests/state/record_node_detail.blood --engine native
```

## What the record adapter reads

After authorization, the [loader](../../adapters/database/postgres/node_detail.blood) looks up the trimmed SID as an alias ID. It uses the resolved SID to read two ordered selections in the same transaction, one for stored nodes and one for node assertions. The [subject index](../../kernel/lookups.blood) excludes edges. A digest identifies candidates. The [handler](../../domains/topology.blood) checks the exact SID after [projection](../../domains/assertions/projection.blood). At equal effective times the last observation from a source wins.

Each selection has at most 500 rows. An empty selection has no count. When a subject receives its first node observation, the [writer](record-fact-counts.md) must add the count and the member together. A stored zero, a larger count, a repeated row or a misplaced member causes a 409 conflict. Discard that transaction. Do not truncate history to fit the qualification limit. An absent current node returns 404.

The [stored node reader](../../adapters/database/postgres/membership.blood) runs first. The [assertion reader](../../adapters/database/postgres/assertion_members.blood) checks the [complete selection](record-fact-counts.md#check-a-complete-selection) before opening any observation. Both paths verify position and identity and read sealed values over 16 KiB individually in the same snapshot. The limits on a query and on rows per selection do not bound peak memory to the size of one page.

## What the checks establish

Require an exhaustive `Proved` result for 160 states and 2,240 generated edges. Ten cases cross two tenants, direct or aliased lookup, a stored node present or absent, and receipt time or the freshness deadline. Five cases cover no observation, a current observation, an equal-time replacement, a future replacement and retirement. Five exercise rejection of a different subject, an edge, a duplicate, a sealed zero or a count of 501, followed by a read of the original data. The model compares complete replies or missing-node status against the full source transaction.

Let Blood select the engine for the generated tape cases. The scenarios use a real service order and compare the indexed result with the encrypted local store, including the consistency position and error details. They check the 500th and 501st observations separately. Generated cases move a misplaced member through a page. Keep the Blood seed to replay a failure.

Run the [private PostgreSQL exercise](postgres-runner.md#exercise-the-private-database) on Linux for SQL and driver coverage. On a fresh database the [live fixture](../../tests/postgres/live.blood) stages a verified source, compares direct and alias reads and checks refusals for missing or invalid input, unauthorized access and an unavailable sequence. It adds a valid stored node to the wrong subject selection and requires a conflict even though a matching observation exists. Closing the transaction discards this entire fixture.

The [read failure checks](../../tests/postgres/assertion_members.blood) also supply an incorrect revision for a large observation and require a conflict. In the same disposable fixture, an observation sealed under the wrong row ID must fail the address check. After adding an extra member without advancing the count, require the count error first. Each failed command must leave records and memberships unchanged.

The finite model excludes SQL, concurrent changes, crash recovery and timing. This fixture compares reads against imported data. A [separate fixture](record-assertion-ingest.md) exercises new observations and checks the updated projection before rolling back.

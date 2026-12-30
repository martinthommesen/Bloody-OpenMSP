# Compare a node lookup with the source

[GetNode](../reference/context.md#getnode) returns one current node for a staff member in the selected company. Run the [scenarios](../../tests/postgres/node_detail.blood) and [state check](../../tests/state/record_node_detail.blood) from the checkout root.

```sh
blood test tests/postgres/node_detail.blood
blood test tests/state/record_node_detail.blood --engine native
blood test tests/postgres/subject_inputs.blood tests/state/record_subject_inputs.blood --engine native
```

## What the record adapter reads

After authorization, the [loader](../../adapters/database/postgres/node_detail.blood) looks up the trimmed SID as an alias ID. It uses the resolved SID to read two ordered selections in the same transaction, one for stored nodes and one for node assertions. The [subject index](../../kernel/lookups.blood) excludes edges. A digest identifies candidates. The [handler](../../domains/topology.blood) checks the exact SID after [projection](../../domains/assertions/projection.blood). At equal effective times the last observation from a source wins.

Each selection has at most 500 rows. An empty selection has no count. When a subject receives its first node observation, the [writer](record-fact-counts.md) must add the count and the member together. A stored zero, a larger count, a repeated row or a misplaced member causes a 409 conflict. Discard that transaction. Do not truncate history to fit the qualification limit. An absent current node returns 404.

The [stored node reader](../../adapters/database/postgres/membership.blood) runs first. The [assertion reader](../../adapters/database/postgres/assertion_members.blood) checks the [complete selection](record-fact-counts.md#check-a-complete-selection) before opening any observation. Both paths verify position and identity and read sealed values over 16 KiB individually in the same snapshot. The limits on a query and on rows per selection do not bound peak memory to the size of one page.

## Check alias and count lookup

After authorization, `GetNode` and [ListNodeAssertions](record-assertion-history.md) use [one query](../../adapters/database/postgres/subject_inputs.blood) to check the literal name. A leading `~` remains part of a command's subject. [Published inventory detail](record-inventory-detail.md) retains its own selector rules.

- If an alias exists, authenticate that record and read the resolved subject's counts separately. A corrupt or misplaced alias must fail. Counts for the alias spelling cannot supply the result.
- Otherwise, return two count slots in order. For `GetNode` they cover stored nodes and node observations. For history they cover node observations and outgoing observations. Open each count only when its selection is due. A failure while reading the first count, membership or record must take precedence over a malformed second count. History checks journal order after both reads.

The response has three text fields per row. An alias can use the full 4 MiB field limit. A direct count has an empty revision and payload only when absent. A revision with no payload requires a point lookup of a count over 16 KiB in the same snapshot. Check the revision again before opening it. An absent assertion count still requires the complete prefix check.

Require exhaustive `Proved` for [SubjectInputs](../../tests/state/record_subject_inputs.blood) with **40 states and 880 transitions**. Cross both commands with twenty cases. Four cover aliases, four cover present or absent counts and three select large counts. The other nine exercise swapped seals, another tenant, changed revision or family, missing or duplicate slots, row width, an absent revision and competing errors. Each step selects either command or any case. Check the resolved subject, count decisions, exact failure and a corrected retry after refusal. This model excludes arbitrary data, SQL execution, transaction cleanup, concurrent writes and timing.

The [native controls](../../tests/postgres/subject_inputs.blood) check literal and aliased names, empty history and missing, stale or misplaced large counts. In the [live node fixture](../../tests/postgres/node_detail.blood), both commands must follow a real alias despite an invalid count for its spelling. A foreign-owner alias must fail. An oversized first count with a missing member must expose the membership error ahead of an invalid second count. Verify unchanged records and memberships after each refusal and discard the transaction.

## What the checks establish

Require an exhaustive `Proved` result for 160 states and 2,240 generated edges. Ten cases cross two tenants, direct or aliased lookup, a stored node present or absent, and receipt time or the freshness deadline. Five cases cover no observation, a current observation, an equal-time replacement, a future replacement and retirement. Five exercise rejection of a different subject, an edge, a duplicate, a sealed zero or a count of 501, followed by a read of the original data. The model compares complete replies or missing-node status against the full source transaction.

Let Blood select the engine for the generated tape cases. The scenarios use a real service order and compare the indexed result with the encrypted local store, including the consistency position and error details. They check the 500th and 501st observations separately. Generated cases move a misplaced member through a page. Keep the Blood seed to replay a failure.

Run the [private PostgreSQL exercise](postgres-runner.md#exercise-the-private-database) on Linux for SQL and driver coverage. On a fresh database the [read controls](../../tests/postgres/read_controls.blood) stage a verified source, compare direct and alias reads and check refusals for missing or invalid input, unauthorized access and an unavailable sequence. The node comparison adds a valid stored node to the wrong subject selection and requires a conflict even though a matching observation exists. Closing the transaction discards this entire fixture.

The [read failure checks](../../tests/postgres/assertion_members.blood) also supply an incorrect revision for a large observation and require a conflict. In the same disposable fixture, an observation sealed under the wrong row ID must fail the address check. After adding an extra member without advancing the count, require the count error first. Each failed command must leave records and memberships unchanged.

The finite model excludes SQL, concurrent changes, crash recovery and timing. This fixture compares reads against imported data. A [separate fixture](record-assertion-ingest.md) exercises new observations and checks the updated projection before rolling back.

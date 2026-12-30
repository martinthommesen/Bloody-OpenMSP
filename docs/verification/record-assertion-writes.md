# Check an assertion batch on selected records

Use [IngestAssertions](../reference/context.md#ingestassertions) or [StreamEdgeAssertions](../reference/automation.md#streamedgeassertions) in the [private PostgreSQL comparison](postgres-runner.md#exercise-the-private-database) with a fresh disposable database and synthetic data. Keep earlier stores intact. The [record adapter](../../adapters/database/postgres/assertions.blood) admits only active TMF621 ticket and TMF642 alarm hubs. A TMF638 or TMF639 subscriber would require delivery effects outside this comparison. The [import and restore checks](../../adapters/database/postgres/deliveries.blood) reject those subscriptions.

The [command boundary](../../adapters/database/postgres/transactions.blood) checks the selected company, current access and consistency before looking up a saved reply. A matching key returns the original result even if the connector has since been disabled. Changed input on the same key conflicts before connector or alias lookup.

For a fresh request the [domain](../../domains/assertions.blood) checks the source before decoding the batch. With `IngestAssertions`, owners, administrators and company operators can select manual priority 70 by omitting both `connector_binding_id` and `connector_binding_version`. They receive 400 for an empty or non-string ID or a version without an ID. Workers without a nonempty string ID receive 403.

An edge principal must use [StreamEdgeAssertions](../reference/automation.md#streamedgeassertions). Before selecting a connector, check any supplied zone against the principal, then read `chunk_index` as an unsigned 64-bit integer. A different zone returns 403 even if the index is missing. A missing or quoted index returns 400 even without a binding. Require an enabled `EDGE_MTLS` binding in the principal’s zone. An owner can also use the stream with an explicit company and can submit manually.

Before saving a chunk, match `total_accepted` to the batch size and `last_acked_chunk_index` to the submitted index, including zero. Each journal entry must identify the actual command. Check [a staged chunk](record-assertion-ingest.md#compare-an-edge-chunk) against the local result.

For connector priority 50, send the exact ID of an enabled binding and its current version as an unsigned JSON integer. A supplied version of the wrong type returns 400. An unknown ID returns 404, including when extra spaces change the ID. An existing binding with an omitted or stale version or a disabled binding returns 409. A saved reply for an earlier accepted input remains available on exact replay after the usual access and consistency checks.

The batch must contain **1 to 1,000 observations**. The adapter validates them in order before looking up aliases. It reads each distinct trimmed subject or edge object URI once in the selected company, at most 2,000 keys. It reserves room for all sequence and row ordinals, one generation and an optional receipt. The ordinary command then runs with the same time and selected rows.

Every accepted observation adds a version-one assertion, row ordinal and journal entry. Repeated subjects retain their order and separate IDs. For each subject the [writer](record-fact-counts.md) accepts up to **500 node observations and 500 outgoing edge observations**. Each limit includes future changes and retirements. A single excess observation rejects the whole transaction. The [4 MiB limit](../../adapters/database/postgres/capacity.blood) applies to each sealed value.

Commit the reply, checkpoint, rows, journal and membership changes together. On any error discard the transaction, including any staged rows if a later membership append fails. After an uncertain commit, reconcile the result or retry with the same key and input. An unkeyed repeat can append more observations.

## Run the offline controls

```sh
blood test tests/postgres/assertion_writes.blood --engine native
blood test tests/state/record_assertion_writes.blood --engine native
blood test tests/postgres/assertion_pairs.blood --engine native
blood test tests/state/record_assertion_pairs.blood --engine native
blood test tests/postgres/assertion_identity.blood --engine native
blood test tests/state/assertion_identity.blood --engine native
```

The [native examples](../../tests/postgres/assertion_writes.blood) check source and error precedence, edge plane and zone, trimmed aliases, invalid subscriptions, altered effects, batch size and the last available sequence, row, generation and receipt slots.

The [model](../../tests/state/record_assertion_writes.blood) requires exhaustive `Proved` with **84 states and 1,176 transitions**. It crosses six submission paths, direct or aliased URIs and seven trials. The ordinary command covers manual submission by an owner, administrator or operator and a connector submission by a worker. The stream covers an edge principal with a zoned binding and an owner with manual input. Both send chunk zero. Each trial uses a node, an edge and a future retirement. Try keyed and unkeyed success, a late invalid lifetime, a foreign edge, discard then retry, replay and changed input.

Each case compares full execution with a projection that substitutes frozen owner rows for database reads. Accepted effects must match the reply, receipt, ordered assertions and journal suffix. Errors must agree exactly and leave the source unchanged. Replay must add no rows or history. This model excludes live SQL, the membership update, concurrent transactions, process failure and restart. A discarded in-memory transaction alone cannot demonstrate database rollback.

## Check grouped inserts

The [writer](../../adapters/database/postgres/assertion_pairs.blood) prepares each row ordinal at revision zero followed by its assertion at revision one. Each value keeps its own [authenticated envelope](../../adapters/database/postgres/records.blood). Six sealed values of at most 1 MiB each fit one insert with 30 bound parameters. A larger value through 4 MiB drains earlier pending records individually and goes in its own insert. The writer also inserts a final group of fewer than six individually. It never retries a failed insert.

For 300 observations with all 600 values at most 1 MiB, expect **100 inserts** for the ordinals and assertions, down from 600. This counts only those statements. It excludes the journal, membership, receipt, other SQL and elapsed time.

The [native checks](../../tests/postgres/assertion_pairs.blood) reopen six values, reject the wrong revision and tenant, check the scalar path selection for a large value and compare seven observations in v25 order. Require exhaustive `Proved` for both [finite models](../../tests/state/record_assertion_pairs.blood).

- `AssertionQueue` has **6 states and 24 transitions**. Each pending count from zero through five takes a sealed size of 1, 1,048,576, 1,048,577 or 4,194,304 bytes. Only a sixth small value completes a group. Large values reset the pending count.
- `AssertionInsert` has **66 states and 1,122 transitions**. At each of six positions, try an exact result, a swap with the next position including wraparound, a missing, extra or duplicated row, a changed tenant, family, key or revision, and short or long rows. Accept only the exact result and swaps. Each step selects a position or a result, including the current selection.

The models check the grouping decision and returned identities. They exclude arbitrary sizes, all permutations beyond the listed swaps, SQL execution and rollback. The database role and schema stay unchanged. The insert returns identifiers and revisions. The [restore check](../../adapters/database/postgres/readback.blood) opens stored content independently.

Run the [private database exercise](postgres-runner.md#exercise-the-private-database) on Linux. In the [command controls](../../tests/postgres/command_controls.blood), the batch write trial reserves the sixth new ordinal to force a duplicate in the second group. Expect a database failure and a refused commit. After closing, check on a fresh connection that the transfer header is absent and the provider and company have no records or members. Import again without the collision and repeat the same keyed request. Compare both the reply and restored partition with v25, including the seventh observation. Replay and changed input on the same key must preserve the image, with a conflict for the change. Close to roll back this trial too and repeat the empty-store check.

## Check source identity

The [source tests](../../tests/postgres/assertion_identity.blood) exercise nine refusals against a v25 snapshot, then reuse the failed keys for valid connector and manual submissions. Check the visible service name and priority after each success. A separate test reconstructs a saved receipt for an earlier empty ID and checks both replay paths. A fresh request with that ID must fail. The edge test covers an unbound principal, a mismatched zone, a quoted version and a corrected chunk.

Require exhaustive `Proved` with **288 states and 6,336 transitions** for [AssertionOrigin](../../tests/state/assertion_identity.blood). Each state selects one of four authors, six ID inputs and twelve version inputs. Every action replaces one selection, including its current value.

- The authors are an owner, admin, company operator and worker.
- The ID is absent, empty, null, numeric, padded or exact.
- The version is absent, `"1"`, `null`, `true`, `1.0`, `1e0`, `-1`, one above the unsigned 64-bit maximum, `0`, `1`, `2` or the maximum.

Each case starts from the same enabled version-one binding. Full and projected commands must agree on the expected status and exact fault or reply. On success, compare all three assertion rows and the receipt, including checks of source, binding and priority on each row. A refusal must preserve the full state and stage no alias, assertion, receipt or journal entry. This finite check covers fresh keyed submissions in one company. It excludes edge streams, historical receipts, live SQL and arbitrary inputs.

The [database trial](record-assertion-ingest.md#compare-the-private-database) repeats the nine source refusals from the native examples. Expect four replies with status 400, three with 403 and two with 409. Check that each fault matches v25 exactly and that the visible sealed records and membership bindings stay unchanged after each refusal.

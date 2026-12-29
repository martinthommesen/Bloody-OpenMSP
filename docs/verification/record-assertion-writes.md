# Check an assertion batch on selected records

Use [IngestAssertions](../reference/context.md#ingestassertions) in the [private PostgreSQL comparison](postgres-runner.md#exercise-the-private-database) with a fresh disposable database and synthetic data. Keep earlier stores intact. The [record adapter](../../adapters/database/postgres/assertions.blood) requires a verified import with only active TMF642 subscriptions. A TMF638 or TMF639 subscriber would require delivery effects outside this comparison. The [import and restore checks](../../adapters/database/postgres/deliveries.blood) reject those subscriptions.

The [command boundary](../../adapters/database/postgres/transactions.blood) checks the selected company, current access and consistency before looking up a saved reply. A matching key returns the original result even if the connector has since been disabled. Changed input on the same key conflicts before connector or alias lookup.

For a fresh request the [domain](../../domains/assertions.blood) checks the source before decoding the batch. Owners, admins and company operators may submit manually. Workers must provide an enabled binding at its current version. The lookup uses nonempty text exactly, including any spaces. Omit `connector_binding_id` for manual input. The current source rule also treats empty or non-text values as manual input and applies the same role check. An edge principal can submit through its own zone's edge stream on the full store. The record comparison excludes that stream and denies the edge principal direct ingestion.

The batch must contain **1 to 1,000 observations**. The adapter validates them in order before looking up aliases. It reads each distinct trimmed subject or edge object URI once in the selected company, at most 2,000 keys. It reserves room for all sequence and row ordinals, one generation and an optional receipt. The ordinary command then runs with the same time and selected rows.

Every accepted observation adds a version-one assertion, row ordinal and journal entry. Repeated subjects retain their order and separate IDs. Node facts, including future changes and retirements, count toward the limit of **500 facts per subject bucket**. Edges keep their rows and history without entering that selection. The [4 MiB limit](../../adapters/database/postgres/capacity.blood) applies to each sealed value.

Commit the reply, checkpoint, rows, journal and membership changes together. On any error discard the transaction, including any staged rows if a later membership append fails. After an uncertain commit, reconcile the result or retry with the same key and input. An unkeyed repeat can append more observations.

## Run the offline controls

```sh
blood test tests/postgres/assertion_writes.blood --engine native
blood test tests/state/record_assertion_writes.blood --engine native
```

The [native examples](../../tests/postgres/assertion_writes.blood) check source and error precedence, edge plane and zone, trimmed aliases, invalid subscriptions, altered effects, batch size and the last available sequence, row, generation and receipt slots.

The [model](../../tests/state/record_assertion_writes.blood) requires exhaustive `Proved` with **56 states and 672 transitions**. It crosses four authors, direct or aliased URIs and seven trials. Each trial uses a node, an edge and a future retirement. The trials cover keyed and unkeyed success, a late invalid lifetime, a foreign edge, discard then retry, replay and changed input. The worker uses the connector and the other three authors use manual input.

Each case compares full execution with a projection that substitutes frozen owner rows for database reads. Accepted effects must match the reply, receipt, ordered assertions and journal suffix. Errors must agree exactly and leave the source unchanged. Replay must add no rows or history. This model excludes live SQL, the membership update, concurrent transactions, process failure and restart. A discarded in-memory transaction alone cannot demonstrate database rollback.
